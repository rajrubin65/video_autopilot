import asyncio
import json
import logging
import os
import time
from typing import Dict, Any, Optional, List
import httpx
from app.services.ai_gateway.base import LLMProvider, ProviderHealth, LLMResponse, ModelInfo

logger = logging.getLogger("creator_studio.grok_adapter")

class GrokAPIAdapter(LLMProvider):
    """
    Direct xAI Grok REST API Adapter with live dynamic model discovery
    via `GET https://api.x.ai/v1/models`.
    """
    def __init__(self, api_key: Optional[str] = None, default_model: str = "grok-2-latest", config: Optional[Dict[str, Any]] = None):
        super().__init__("grok", config)
        self.api_key = api_key or os.environ.get("GROK_API_KEY") or os.environ.get("XAI_API_KEY", "")
        self.default_model = default_model
        self.base_url = "https://api.x.ai/v1/chat/completions"
        self.supported_models = ["grok-2-latest", "grok-2-mini", "grok-beta"]

    async def list_models(self) -> List[ModelInfo]:
        """
        Dynamically calls xAI Grok API endpoint:
        `GET https://api.x.ai/v1/models`
        """
        if not self.api_key:
            return self._fallback_models()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.get("https://api.x.ai/v1/models", headers=headers)
                if res.status_code == 200:
                    data = res.json()
                    raw_models = data.get("data", [])
                    models: List[ModelInfo] = []
                    for item in raw_models:
                        model_id = item.get("id")
                        if not model_id:
                            continue

                        display_name = model_id.replace("-", " ").title()
                        if "grok" in model_id.lower():
                            display_name = f"xAI {display_name}"

                        models.append(ModelInfo(
                            id=model_id,
                            display_name=display_name,
                            description=f"xAI official model {model_id}",
                            provider="grok",
                            is_default=(model_id == self.default_model)
                        ))

                    if models:
                        self.supported_models = [m.id for m in models]
                        return models
                else:
                    logger.warning(f"xAI API returned status {res.status_code} when listing models: {res.text[:120]}")
        except Exception as e:
            logger.warning(f"Error calling xAI Grok models endpoint: {e}. Returning fallback models.")

        return self._fallback_models()

    def _fallback_models(self) -> List[ModelInfo]:
        defaults = [
            ("grok-2-latest", "xAI Grok 2 (Latest)", "Flagship frontier reasoning and viral scriptwriting"),
            ("grok-2-mini", "xAI Grok 2 Mini", "High-efficiency model for quick trend insights and prompt refinement"),
            ("grok-beta", "xAI Grok Beta", "Experimental research model from xAI"),
        ]
        return [
            ModelInfo(
                id=mid,
                display_name=dname,
                description=desc,
                provider="grok",
                is_default=(mid == self.default_model)
            ) for mid, dname, desc in defaults
        ]

    async def health_check(self) -> ProviderHealth:
        start_time = time.time()
        if not self.api_key:
            return ProviderHealth(
                status="DEGRADED",
                latency_ms=0.0,
                message="xAI Grok API Key not configured. Set GROK_API_KEY via .env or UI.",
                provider_name="xAI Grok Gateway",
                capabilities=["text-generation", "fast-reasoning", "viral-scripting"],
                available_models=self.supported_models
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        try:
            async with httpx.AsyncClient(timeout=6.0) as client:
                res = await client.get("https://api.x.ai/v1/models", headers=headers)
                elapsed = (time.time() - start_time) * 1000
                if res.status_code == 200:
                    models = await self.list_models()
                    return ProviderHealth(
                        status="HEALTHY",
                        latency_ms=round(elapsed, 2),
                        message=f"xAI Grok API active. Live models queried: {len(models)}.",
                        provider_name="xAI Grok Gateway",
                        capabilities=["text-generation", "real-time-wit", "multi-scene-scripting"],
                        available_models=[m.id for m in models]
                    )
                else:
                    return ProviderHealth(
                        status="DEGRADED",
                        latency_ms=round(elapsed, 2),
                        message=f"xAI API returned HTTP {res.status_code}: {res.text[:100]}",
                        provider_name="xAI Grok Gateway",
                        capabilities=[],
                        available_models=self.supported_models
                    )
        except Exception as e:
            return ProviderHealth(
                status="DEGRADED",
                latency_ms=(time.time() - start_time) * 1000,
                message=f"Grok connectivity check failed: {str(e)}",
                provider_name="xAI Grok Gateway",
                capabilities=[],
                available_models=self.supported_models
            )

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> LLMResponse:
        options = options or {}
        model = options.get("model") or self.default_model
        start_time = time.time()

        if not self.api_key:
            raise RuntimeError("GROK_API_KEY (or XAI_API_KEY) is not configured.")

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": model,
            "messages": messages,
            "temperature": float(options.get("temperature", 0.7)),
            "max_tokens": int(options.get("max_tokens", 4096)),
        }

        try:
            async with httpx.AsyncClient(timeout=float(options.get("timeout", 45.0))) as client:
                res = await client.post(self.base_url, headers=headers, json=payload)
                elapsed = (time.time() - start_time) * 1000

                if res.status_code != 200:
                    raise RuntimeError(f"Grok API error ({res.status_code}): {res.text}")

                data = res.json()
                choices = data.get("choices", [])
                if not choices:
                    raise RuntimeError("No choice returned from xAI Grok API.")

                output_text = choices[0].get("message", {}).get("content", "").strip()

                # Attempt JSON extraction
                structured = None
                if "{" in output_text and "}" in output_text:
                    try:
                        s_idx = output_text.find("{")
                        e_idx = output_text.rfind("}") + 1
                        structured = json.loads(output_text[s_idx:e_idx])
                    except Exception:
                        pass

                return LLMResponse(
                    content=output_text,
                    structured_data=structured,
                    provider="grok",
                    model=model,
                    tokens_used=len(output_text.split()),
                    latency_ms=round(elapsed, 2)
                )
        except Exception as e:
            logger.error(f"Grok generation error: {e}")
            raise
