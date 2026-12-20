from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import subprocess, tempfile, json, sys, os
ROOT=Path(__file__).resolve().parent
ENGINE=ROOT/'recognition'
from http.cookies import SimpleCookie
from urllib.parse import parse_qs
import secrets, hashlib, time
from accounts import load_accounts
import journeys
journeys.setup()
accounts = load_accounts()
sessions = {}
checks = {}

class Handler(BaseHTTPRequestHandler):
 def token(self):
  cookies = SimpleCookie()
  try:
   cookies.load(self.headers.get('Cookie', ''))
   return cookies['gr_session'].value
  except Exception:
   return ''

 def role(self):
  role, expiry = sessions.get(self.token(), ('', 0))
  return role if expiry > time.time() else ''

 def page(self, text, code=200):
  data = text.encode()
  self.send_response(code)
  self.send_header('Content-Type','text/html; charset=utf-8')
  self.send_header('Cache-Control','no-store')
  self.end_headers()
  self.wfile.write(data)

 def redirect(self, cookie):
  self.send_response(303)
  self.send_header('Set-Cookie',cookie+'; HttpOnly; SameSite=Strict; Path=/')
  self.send_header('Location','/')
  self.end_headers()

 def do_GET(self):
  assets={'/app.webmanifest': 'application/manifest+json', '/icon192.png': 'image/png', '/icon512.png': 'image/png'}
  if self.path in assets:
   data=(ROOT/self.path[1:]).read_bytes()
   self.send_response(200)
   self.send_header("Content-Type",assets[self.path])
   self.end_headers()
   self.wfile.write(data); return
  if self.path=='/state':
   if not self.role(): self.send_error(401); return
   self.json(journeys.snapshot(self.role())); return
  if self.path not in ('/', '/index.html'):
   self.send_error(404); return
  role = self.role()
  if not role:
   self.page((ROOT/'login.html').read_text().replace('LOGIN_ERROR',''))
   return
  self.page((ROOT/'index.html').read_text().replace('SIGNED_IN_ROLE',role))

 def json(self, obj, code=200):
  self.send_response(code)
  self.send_header('Content-Type','application/json')
  self.send_header('Cache-Control','no-store')
  self.end_headers()
  self.wfile.write(json.dumps(obj).encode())

 def do_POST(self):
  if self.path == '/login':
   size = self.headers.get('Content-Length','0')
   if not size.isdecimal() or int(size)>4096:
    self.send_error(400); return
   form=parse_qs(self.rfile.read(int(size)).decode(errors='replace'))
   role=form.get('role',[''])[0]
   password=form.get('password',[''])[0]
   if role in accounts and form.get('username') == [role] and secrets.compare_digest(accounts[role],hashlib.sha256(password.encode()).digest()):
    token=secrets.token_urlsafe(32)
    sessions[token]=(role,time.time()+8*3600)
    self.redirect('gr_session='+token)
   else:
    self.page((ROOT/'login.html').read_text().replace('LOGIN_ERROR','Check your workspace, account name and password.'),401)
   return
  if self.path == '/logout':
   sessions.pop(self.token(),None)
   self.redirect('gr_session=; Max-Age=0')
   return
  if self.path=='/action':
   token=self.token()
   if not self.role(): self.send_error(401); return
   try:
    n=int(self.headers.get('Content-Length',0))
    if not 0<n<8192: raise ValueError('Invalid request')
    d=json.loads(self.rfile.read(n))
    op=d['op']
    if op in ('board','exit'):
     check=checks.get(token,{})
     if d.get('method')=='manual':
      if check.get('attempts',0)<3: raise ValueError('Three failed checks required')
     elif check.get('student')!=d.get('student'): raise ValueError('Scan the student first')
     else: d['method']='face'
    journeys.action(self.role(),op,d)
    if op in ('board','exit','start','end'): checks.pop(token,None)
    self.json({'ok':True})
   except (ValueError,KeyError,TypeError) as e: self.json({'error':str(e)},400)
   return
  if self.path!='/recognize': self.send_error(404); return
  if self.role()!='conductor': self.send_error(403); return
  try:
   length=int(self.headers.get('Content-Length','0'))
   if length<1 or length>8*1024*1024: raise ValueError('Choose an image under 8 MB.')
   if not any((ENGINE/'records').glob('*.npz')):
    raise ValueError('Recognition needs local enrolment records. See the README for setup.')
   with tempfile.TemporaryDirectory() as folder:
    image_path=Path(folder)/'scan.jpg'
    image_path.write_bytes(self.rfile.read(length))
    env=os.environ.copy(); env['PYTHONPATH']=str(ENGINE)
    p=subprocess.run([sys.executable,'-B',str(ENGINE/'recognize.py'),'--image',str(image_path)],cwd=ENGINE,env=env,capture_output=True,text=True,timeout=30)
   if p.returncode: raise ValueError('Recognition could not run. Check the Python packages, model files and enrolment records, and try a clear JPEG or PNG.')
   lines=p.stdout.splitlines()
   labels=[x for x in lines if x.startswith(('MATCH:', 'UNKNOWN'))]
   assignments = {'Diana': 'Route 04', 'Bob': 'Route 07', 'Charlie': 'Route 04', 'Ethan': 'Route 07', 'Sumit': 'Route 04'}
   result = {'faces': len(labels), 'status': 'no_face'}
   if len(labels) > 1:
    result['status'] = 'multiple_faces'
   elif len(labels) == 1 and labels[0].startswith('UNKNOWN'):
    result['status'] = 'unknown'
   elif len(labels) == 1:
    name = labels[0][6:].strip().rsplit(' (', 1)[0]
    with journeys.database() as q:
     row=q("select id,vehicle from students where school='school' and face=?",(name,)).fetchone()
    vehicle=row['vehicle'] if row else None
    result.update(name=name,student=row['id'] if row else None,assigned_route=vehicle,status=('correct_bus' if vehicle=='Van 04' else 'wrong_bus' if vehicle else 'unassigned'))
   prev=checks.get(self.token(),{})
   attempts=prev.get('attempts',0)+1 if result['status']=='unknown' else 0
   result['attempts']=attempts
   checks[self.token()]={'attempts':attempts,'student':result.get('student') if result['status']=='correct_bus' else None}
   if result['status']=='wrong_bus':
    try: journeys.action('conductor','wrong',result)
    except ValueError: pass
   data=json.dumps(result).encode()
   self.send_response(200)
  except Exception as e:
   data=json.dumps({'error':str(e)}).encode(); self.send_response(400)
  self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
if __name__=='__main__':
 print('GuardianRoute ready at http://127.0.0.1:8766',flush=True)
 HTTPServer(('127.0.0.1',8766),Handler).serve_forever()
