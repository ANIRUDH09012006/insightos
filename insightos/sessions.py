"""Bounded, process-local reports for the loopback-only analytics API."""
from collections import deque
from secrets import token_urlsafe
from threading import Lock
from time import monotonic
from fastapi import HTTPException
import duckdb

def install_sessions(api, path, query_model, ask):
    sessions={}
    lock=Lock()
    lifetime=1800
    def get(token):
        now=monotonic()
        for expired in [key for key, (until,_) in sessions.items() if until<=now]:
            sessions.pop(expired)
        if token is not None and token not in sessions:
            raise HTTPException(404,'Unknown or expired session')
        return sessions[token][1] if token else None

    @api.post('/sessions',status_code=201)
    def start():
        with lock:
            get(None)
            if len(sessions)>=32:
                raise HTTPException(429,'Session limit reached')
            token=token_urlsafe(24)
            sessions[token]=(monotonic()+lifetime,deque(maxlen=10))
        return {'session_id':token,'expires_in_seconds':lifetime}

    def session_query(session_id:str,body):
        with lock:
            get(session_id)
        if not path.is_file():
            raise HTTPException(503,'No dataset provisioned')
        try:
            evidence=ask(path,body.question,max_results=50,planner=body.planner)
        except (ValueError,duckdb.Error) as e:
            raise HTTPException(422,'Unsupported query or incompatible data') from e
        with lock:
            get(session_id).append({'question':body.question,**evidence})
        return evidence
    session_query.__annotations__['body']=query_model
    api.post('/sessions/{session_id}/query')(session_query)

    @api.get('/sessions/{session_id}/report')
    def report(session_id:str):
        with lock:
            evidence=list(get(session_id))
        return {'queries':len(evidence),'evidence':evidence}
