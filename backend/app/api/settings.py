from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.ai_settings import load_settings, save_settings
from app.services.ai_extraction import test_connection, ExtractionUnavailable

router = APIRouter()

class AISettings(BaseModel):
    provider: str
    endpoint: str = Field(min_length=1, max_length=2048)
    model: str = Field(default='', max_length=200)
    api_key: str = Field(default='', max_length=4096)
    clear_key: bool = False
    remote_confirmed: bool = False


def public(settings):
    return {k:v for k,v in settings.items() if k!='api_key'} | {'has_api_key':bool(settings.get('api_key'))}

@router.get('/settings')
def get_settings(): return public(load_settings())

@router.put('/settings')
def update_settings(data: AISettings):
    value=data.model_dump()
    old=load_settings()
    if not data.api_key and not data.clear_key and old['endpoint']==data.endpoint.strip().rstrip('/') and old['provider']==data.provider:
        value['api_key']=old['api_key']
    try: return public(save_settings(value))
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc

@router.post('/settings/test')
def check_settings():
    try: return test_connection()
    except ExtractionUnavailable as exc: raise HTTPException(503,str(exc)) from exc
