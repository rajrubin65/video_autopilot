from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from app.services.ai_gateway.router import ai_router
from app.services.ai_gateway.base import ModelInfo

router = APIRouter()

class SetActiveRequest(BaseModel):
    provider_key: str

class SetActiveModelRequest(BaseModel):
    provider_key: str
    model_id: str

class ConfigureProviderRequest(BaseModel):
    provider_key: str
    api_key: str

@router.get("/health")
async def get_providers_health():
    """
    Returns health status, latency, capabilities, and live discovered models for each provider.
    """
    return await ai_router.get_all_health()

@router.get("/active")
def get_active_provider():
    return {
        "active_llm_provider": ai_router.active_llm_provider,
        "active_models": ai_router.active_models,
        "available_providers": ["antigravity_cli", "gemini", "grok"]
    }

@router.post("/set-active")
def set_active_provider(req: SetActiveRequest):
    success = ai_router.set_active_provider(req.provider_key)
    if not success:
        raise HTTPException(status_code=400, detail=f"Provider '{req.provider_key}' not found.")
    return {"status": "SUCCESS", "active_provider": ai_router.active_llm_provider}

@router.post("/set-active-model")
def set_active_model(req: SetActiveModelRequest):
    """
    Sets the active model used for generation by a specific provider.
    """
    success = ai_router.set_active_model(req.provider_key, req.model_id)
    if not success:
        raise HTTPException(status_code=400, detail=f"Failed to set model for provider '{req.provider_key}'.")
    return {
        "status": "SUCCESS",
        "provider_key": req.provider_key,
        "active_model": ai_router.get_active_model(req.provider_key)
    }

@router.get("/models", response_model=Dict[str, List[ModelInfo]])
async def get_all_provider_models():
    """
    Dynamically queries Google Gemini, xAI Grok, and Antigravity CLI to return live models.
    """
    return await ai_router.list_models()

@router.get("/{provider_key}/models", response_model=List[ModelInfo])
async def get_provider_models(provider_key: str):
    """
    Dynamically queries the specific provider API (e.g. Gemini, Grok, or agy.exe) to fetch its current models.
    """
    res = await ai_router.list_models(provider_key)
    if provider_key not in res:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_key}' not found.")
    return res[provider_key]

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
