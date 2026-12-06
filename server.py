from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import subprocess, tempfile, json, sys, os
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path not in ('/', '/index.html'):
   self.send_error(404); return
  data=(ROOT/'index.html').read_bytes()
  self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
 def do_POST(self):
  if self.path!='/recognize': self.send_error(404); return
  try:
   length=int(self.headers.get('Content-Length','0'))
   if length<1 or length>8*1024*1024: raise ValueError('Choose an image under 8 MB.')
   with tempfile.NamedTemporaryFile(suffix='.jpg') as f:
    f.write(self.rfile.read(length)); f.flush()
    env=os.environ.copy(); env['PYTHONPATH']=str(PROJECT/'EDI')
    p=subprocess.run([str(PROJECT/'.edi-venv/bin/python'),'-B',str(PROJECT/'mac_recognize.py'),'--image',f.name],cwd=PROJECT/'EDI',env=env,capture_output=True,text=True,timeout=30)
   if p.returncode: raise ValueError('Could not read this image. Try a clear JPEG or PNG.')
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
    route = assignments.get(name)
    result.update(name=name, assigned_route=route, status=('correct_bus' if route == 'Route 04' else 'wrong_bus' if route else 'unassigned'))
   data=json.dumps(result).encode()
   self.send_response(200)
  except Exception as e:
   data=json.dumps({'error':str(e)}).encode(); self.send_response(400)
  self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
if __name__=='__main__':
 print('GuardianRoute ready at http://127.0.0.1:8766',flush=True)
 HTTPServer(('127.0.0.1',8766),Handler).serve_forever()
