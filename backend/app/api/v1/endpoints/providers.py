from typing import Dict, Any, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import AIProviderConfig, AIModelConfig
from app.services.ai_gateway.router import ai_router

router = APIRouter()

@router.get("/health")
async def get_providers_health():
    return await ai_router.get_all_health()

@router.get("/registered")
def get_registered_providers(db: Session = Depends(get_db)):
    providers = db.query(AIProviderConfig).all()
    if not providers:
        # Seed default provider configs
        default_p = AIProviderConfig(
            name="Antigravity CLI Gateway",
            provider_type="LLM",
            adapter_key="antigravity_cli",
            is_enabled=True,
            is_default=True,
            health_status="HEALTHY",
            concurrency_limit=5
        )
        mock_p = AIProviderConfig(
            name="Deterministic Studio Mock",
            provider_type="MULTI_MODAL",
            adapter_key="mock",
            is_enabled=True,
            is_default=False,
            health_status="HEALTHY",
            concurrency_limit=10
        )
        db.add_all([default_p, mock_p])
        db.commit()
        providers = [default_p, mock_p]
    return providers

@router.post("/test-connectivity/{provider_key}")
async def test_connectivity(provider_key: str):
    health = await ai_router.get_all_health()
    return health.get(f"llm_{provider_key}") or health.get(provider_key) or {"status": "UNCHECKED"}
