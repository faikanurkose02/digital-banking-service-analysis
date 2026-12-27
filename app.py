"""Synthetic service-request prototype. Headers identify demo actors, not real authentication."""
from pathlib import Path
from contextlib import closing
import os
import sqlite3
from typing import Literal
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field, ConfigDict

ROOT = Path(__file__).resolve().parent
TRANSITIONS = {'OPEN': {'IN_PROGRESS','CANCELLED'}, 'IN_PROGRESS': {'RESOLVED','CANCELLED'},
               'RESOLVED': set(), 'CANCELLED': set()}
Category = Literal['statement','profile','card_delivery','general']
Status = Literal['OPEN','IN_PROGRESS','RESOLVED','CANCELLED']

class NewRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    category: Category
    description: str = Field(min_length=10,max_length=300)
class UpdateStatus(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    status: Status
    note: str = Field(default='',max_length=200)

def create_app(db_path: str | Path = ROOT / 'demo.db') -> FastAPI:
    def connect():
        con = sqlite3.connect(db_path, timeout=5)
        con.row_factory = sqlite3.Row
        con.execute('PRAGMA foreign_keys=ON')
        return con
    with closing(connect()) as con, con:
        con.executescript((ROOT/'sql/schema.sql').read_text())
    app = FastAPI(title='Digital Banking Service Request API', version='1.0.0',
                  description='Portfolio prototype, using synthetic users and simulated role headers only.')
    def actor(role, user):
        if role == 'agent' and user == 'A001': return ('agent',user)
        if role == 'customer':
            with closing(connect()) as con:
                if con.execute('SELECT 1 FROM customer WHERE customer_id=?',(user,)).fetchone():
                    return ('customer',user)
        raise HTTPException(403,'Invalid demo actor')
    def lookup(con, rid, identity):
        row = con.execute('SELECT * FROM service_request WHERE request_id=?',(rid,)).fetchone()
        if row is None or (identity[0]=='customer' and row['customer_id']!=identity[1]):
            raise HTTPException(404,'Request not found')
        return row
    @app.get('/health')
    def health(): return {'status':'ok'}
    @app.post('/requests',status_code=201)
    def create(body:NewRequest,x_role:str=Header(),x_actor:str=Header()):
        identity=actor(x_role,x_actor)
        if identity[0]!='customer': raise HTTPException(403,'Customer role required')
        with closing(connect()) as con, con:
            cursor=con.execute('INSERT INTO service_request(customer_id,category,description) VALUES (?,?,?)',
                               (identity[1],body.category,body.description))
            rid=cursor.lastrowid
            con.execute("INSERT INTO request_event(request_id,actor,new_status) VALUES (?,?,'OPEN')",
                        (rid,identity[1]))
            return dict(lookup(con,rid,identity))
    @app.get('/requests')
    def list_requests(x_role:str=Header(),x_actor:str=Header(),status:Status|None=None):
        identity=actor(x_role,x_actor)
        filters=[]; params=[]
        if identity[0]=='customer': filters.append('customer_id=?');params.append(identity[1])
        if status: filters.append('status=?');params.append(status)
        query='SELECT * FROM service_request'+(' WHERE '+' AND '.join(filters) if filters else '')+' ORDER BY request_id'
        with closing(connect()) as con:
            return [dict(row) for row in con.execute(query,params)]
    @app.get('/requests/{rid}')
    def detail(rid:int,x_role:str=Header(),x_actor:str=Header()):
        identity=actor(x_role,x_actor)
        with closing(connect()) as con:
            row=dict(lookup(con,rid,identity))
            row['history']=[dict(r) for r in con.execute('SELECT * FROM request_event WHERE request_id=? ORDER BY event_id',(rid,))]
            return row
    @app.patch('/requests/{rid}/status')
    def update(rid:int,body:UpdateStatus,x_role:str=Header(),x_actor:str=Header()):
        identity=actor(x_role,x_actor)
        with closing(connect()) as con, con:
            con.execute('BEGIN IMMEDIATE')
            row=lookup(con,rid,identity); old=row['status']
            if identity[0]=='customer' and not (old=='OPEN' and body.status=='CANCELLED'):
                raise HTTPException(403,'Customer may only cancel an open request')
            if body.status not in TRANSITIONS[old]:
                raise HTTPException(409,'Invalid status transition')
            if body.status=='RESOLVED' and not body.note:
                raise HTTPException(422,'Resolution note required')
            con.execute('UPDATE service_request SET status=?,updated_at=CURRENT_TIMESTAMP WHERE request_id=?',(body.status,rid))
            con.execute('INSERT INTO request_event(request_id,actor,old_status,new_status,note) VALUES (?,?,?,?,?)',
                        (rid,identity[1],old,body.status,body.note))
            return dict(lookup(con,rid,identity))
    return app

app=create_app(os.environ.get('DEMO_DB',str(ROOT/'demo.db')))
