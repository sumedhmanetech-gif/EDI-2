"""Persistent trip records. Set GUARDIAN_DATABASE_URL for PostgreSQL."""
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

@contextmanager
def database():
    url = os.environ.get('GUARDIAN_DATABASE_URL')
    if url:
        import psycopg
        from psycopg.rows import dict_row
        conn = psycopg.connect(url, row_factory=dict_row)
    else:
        conn = sqlite3.connect(Path(__file__).with_name('.journeys.sqlite'))
        conn.row_factory = sqlite3.Row
    def query(sql, args=()):
        return conn.execute(sql.replace('?', '%s') if url else sql, args)
    try:
        yield query
        conn.commit()
    finally:
        conn.close()

def setup():
    with database() as q:
        for definition in [
            'students(id text primary key,name text,face text unique,vehicle text,parent_id text,school text)',
            'vehicles(id text primary key,route text,driver text,owner_id text,school text)',
            'trips(id text primary key,vehicle text,started bigint,ended bigint,lat real,lon real,located bigint)',
            'events(trip text,student text,kind text,actor text,method text,at bigint,primary key(trip,student,kind))',
            'alerts(id text primary key,trip text,student text,reason text,at bigint,note text,reviewer text)']:
            q('create table if not exists '+definition)
        q('create unique index if not exists active_vehicle on trips(vehicle) where ended is null')
        for v in [('Van 04','Route 04','Anil','owner','school'),('Bus 07','Route 07','Priya','owner','school')]:
            q('insert into vehicles values(?,?,?,?,?) on conflict do nothing',v)
        for s in [('s1','Diana','Diana','Van 04','parent','school'),('s2','Bob','Bob','Bus 07','parent2','school'),('s3','Charlie','Charlie','Van 04','parent2','school')]:
            q('insert into students values(?,?,?,?,?,?) on conflict do nothing',s)

def snapshot(role):
    with database() as q:
        scope,args={'parent':('parent_id=?',('parent',)), 'school':('school=?',('school',)), 'conductor':('vehicle=?',('Van 04',)), 'owner':('1=0',())}[role]
        students=[dict(r) for r in q('select id,name,vehicle from students where '+scope,args)]
        fleet={'school':"school='school'",'owner':"owner_id='owner'",'conductor':"id='Van 04'",'parent':"id in(select vehicle from students where parent_id='parent')"}[role]
        vehicles=[dict(r) for r in q('select * from vehicles where '+fleet)]
        trips=[dict(r) for r in q('select * from trips where vehicle in(select id from vehicles where '+fleet+') order by started desc')]
        events=[dict(r) for r in q('select e.*,s.name from events e join students s on s.id=e.student where s.id in(select id from students where '+scope+') order by at desc',args)]
        alerts=[dict(r) for r in q("select a.* from alerts a join trips t on t.id=a.trip join vehicles v on v.id=t.vehicle where v.school='school' order by at desc")] if role=='school' else []
        return dict(students=students,vehicles=vehicles,trips=trips,events=events,alerts=alerts)

def action(role, op, data):
    import uuid
    now=int(time.time())
    with database() as q:
        if role=='school' and op=='assign':
            if not q("select id from vehicles where school='school' and id=?",(data['vehicle'],)).fetchone(): raise ValueError('Unknown vehicle')
            q("update students set vehicle=? where school='school' and id=?",(data['vehicle'],data['student']))
            return
        if role=='school' and op=='review':
            q("update alerts set note=?,reviewer='school' where id=? and reviewer is null and trip in(select t.id from trips t join vehicles v on t.vehicle=v.id where v.school='school')",(data['note'][:500],data['id']))
            return
        if role!='conductor': raise ValueError('Workspace cannot perform this action')
        trip=q("select id from trips where vehicle='Van 04' and ended is null").fetchone()
        if op=='start':
            if not trip: q("insert into trips(id,vehicle,started) values(?,'Van 04',?)",(str(uuid.uuid4()),now))
            return
        if not trip: raise ValueError('Start a trip first')
        tid=trip['id']
        if op=='end':
            for r in q("select student from events where trip=? and kind='board' except select student from events where trip=? and kind='exit'",(tid,tid)).fetchall():
                q('insert into alerts values(?,?,?,?,?,null,null)',(str(uuid.uuid4()),tid,r['student'],'Missing exit',now))
            q('update trips set ended=? where id=?',(now,tid))
        elif op=='location':
            lat,lon=float(data['lat']),float(data['lon'])
            if not (-90<=lat<=90 and -180<=lon<=180): raise ValueError('Invalid coordinates')
            q('update trips set lat=?,lon=?,located=? where id=?',(lat,lon,now,tid))
        elif op=='wrong':
            q('insert into alerts values(?,?,?,?,?,null,null) on conflict do nothing',(tid+':wrong:'+data['student'],tid,data['student'],'Wrong vehicle',now))
        elif op in ('board','exit'):
            if not q("select id from students where id=? and vehicle='Van 04'",(data['student'],)).fetchone(): raise ValueError('Assignment does not match')
            if op=='exit' and not q("select at from events where trip=? and student=? and kind='board'",(tid,data['student'])).fetchone(): raise ValueError('No prior boarding')
            q("insert into events values(?,?,?,'conductor',?,?) on conflict do nothing",(tid,data['student'],op,data['method'],now))
        else: raise ValueError('Unknown action')
