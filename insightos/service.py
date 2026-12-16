"""Local API for answering questions against a single provisioned DuckDB file."""
from pathlib import Path
import duckdb
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .advanced import ask_sql
from .sessions import install_sessions

class Query(BaseModel):
    question:str=Field(min_length=1,max_length=500)

def make_app(path):
    path=Path(path).resolve()
    api=FastAPI(title='InsightOS Local Analytics')
    @api.get('/health')
    def health():
        return {'ready':path.is_file()}
    @api.post('/query')
    def query(body:Query):
        if not path.is_file():
            raise HTTPException(503,'No dataset provisioned')
        try:
            return ask_sql(path,body.question)
        except (ValueError,duckdb.Error) as e:
            raise HTTPException(422,'Unsupported query or incompatible data') from e
    install_sessions(api,path,Query,ask_sql)
    return api

def app():
    import os
    return make_app(os.environ['INSIGHTOS_DATABASE'])
