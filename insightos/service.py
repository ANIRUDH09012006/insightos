"""Local API for answering questions against a single provisioned DuckDB file."""
from pathlib import Path
from functools import partial
from typing import Literal
import os
import duckdb
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from .advanced import ask_sql
from .sessions import install_sessions
from .local_llm import analytics_plan
from .clean import preview_recipe

class Query(BaseModel):
    question:str=Field(min_length=1,max_length=500)
    planner: Literal['rules', 'local'] = 'rules'

class CleaningRecipe(BaseModel):
    model_config = ConfigDict(extra='forbid')
    drop_columns: list[str] = Field(default_factory=list, max_length=20)
    trim_strings: list[str] = Field(default_factory=list, max_length=20)

def make_app(path, local_model=None):
    path=Path(path).resolve()
    api=FastAPI(title='InsightOS Local Analytics')
    def ask(path, question, *, planner='rules', max_results=None):
        if planner == 'local' and not local_model:
            raise HTTPException(503, 'Configure INSIGHTOS_OLLAMA_MODEL to use the local planner')
        plan = partial(analytics_plan, model=local_model) if planner == 'local' else None
        return ask_sql(path, question, max_results=max_results, planner=plan)
    @api.get('/health')
    def health():
        return {'ready':path.is_file()}
    @api.post('/query')
    def query(body:Query):
        if not path.is_file():
            raise HTTPException(503,'No dataset provisioned')
        try:
            return ask(path,body.question,planner=body.planner)
        except (ValueError,duckdb.Error) as e:
            raise HTTPException(422,'Unsupported query or incompatible data') from e
    @api.post('/cleaning/preview')
    def cleaning_preview(recipe:CleaningRecipe):
        if not path.is_file():
            raise HTTPException(503,'No dataset provisioned')
        try:
            with duckdb.connect(str(path),read_only=True,config={'threads':1,'memory_limit':'512MB',
                                'enable_external_access':False}) as db:
                total=db.execute('SELECT COUNT(*) FROM source_data').fetchone()[0]
                frame=db.execute('SELECT * FROM source_data LIMIT 10000').fetchdf()
            summary,_=preview_recipe(frame,recipe.model_dump())
            return {**summary,'total_rows':total,'sampled':total>len(frame),
                    'applied':False}
        except (ValueError,duckdb.Error) as e:
            raise HTTPException(422,'Unknown cleaning rule or column') from e
    install_sessions(api,path,Query,ask)
    dist = Path(__file__).resolve().parents[1] / 'frontend' / 'dist'
    if (dist / 'index.html').is_file():
        api.mount('/', StaticFiles(directory=dist, html=True), name='frontend')
    return api

def app():
    return make_app(os.environ['INSIGHTOS_DATABASE'], os.environ.get('INSIGHTOS_OLLAMA_MODEL'))
