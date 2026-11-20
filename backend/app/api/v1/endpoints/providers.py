from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.ai_gateway.router import ai_router

router = APIRouter()

class SetActiveRequest(BaseModel):
    provider_key: str

class ConfigureProviderRequest(BaseModel):
    provider_key: str
    api_key: str

@router.get("/health")
async def get_providers_health():
    return await ai_router.get_all_health()

@router.get("/active")
def get_active_provider():
    return {
        "active_llm_provider": ai_router.active_llm_provider,
        "available_providers": ["antigravity_cli", "gemini", "grok"]
    }

@router.post("/set-active")
def set_active_provider(req: SetActiveRequest):
    success = ai_router.set_active_provider(req.provider_key)
    if not success:
        raise HTTPException(status_code=400, detail=f"Provider '{req.provider_key}' not found.")
    return {"status": "SUCCESS", "active_provider": ai_router.active_llm_provider}

@router.post("/configure")
def configure_provider(req: ConfigureProviderRequest):
    ai_router.update_provider_key(req.provider_key, req.api_key)
    return {"status": "SUCCESS", "configured": req.provider_key}

@router.post("/test-connectivity/{provider_key}")
async def test_connectivity(provider_key: str):
    provider = ai_router.llm_providers.get(provider_key)
    if not provider:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_key}' not registered.")
    health = await provider.health_check()
    return health
