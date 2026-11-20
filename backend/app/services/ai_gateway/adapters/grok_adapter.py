import asyncio
import json
import logging
import os
import time
from typing import Dict, Any, Optional
import httpx
from app.services.ai_gateway.base import LLMProvider, ProviderHealth, LLMResponse

logger = logging.getLogger("creator_studio.grok_adapter")

class GrokAPIAdapter(LLMProvider):
    """
    Direct xAI Grok REST API Adapter (grok-2-latest, grok-2-mini).
    """
    def __init__(self, api_key: Optional[str] = None, default_model: str = "grok-2-latest", config: Optional[Dict[str, Any]] = None):
        super().__init__("grok", config)
        self.api_key = api_key or os.environ.get("GROK_API_KEY") or os.environ.get("XAI_API_KEY", "")
        self.default_model = default_model
        self.base_url = "https://api.x.ai/v1/chat/completions"
        self.supported_models = ["grok-2-latest", "grok-2-mini", "grok-beta"]

    async def health_check(self) -> ProviderHealth:
        start_time = time.time()
        if not self.api_key:
            return ProviderHealth(
                status="DEGRADED",
                latency_ms=0.0,
                message="xAI Grok API Key not configured. Set GROK_API_KEY via .env or UI.",
                provider_name="xAI Grok Gateway",
                capabilities=["text-generation", "fast-reasoning", "viral-scripting"]
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        # Lightweight check
        try:
            async with httpx.AsyncClient(timeout=6.0) as client:
                res = await client.get("https://api.x.ai/v1/models", headers=headers)
                elapsed = (time.time() - start_time) * 1000
                if res.status_code == 200:
                    return ProviderHealth(
                        status="HEALTHY",
                        latency_ms=round(elapsed, 2),
                        message="xAI Grok API active and authenticated.",
                        provider_name="xAI Grok Gateway",
                        capabilities=["text-generation", "real-time-wit", "multi-scene-scripting"]
                    )
                else:
                    return ProviderHealth(
                        status="DEGRADED",
                        latency_ms=round(elapsed, 2),
                        message=f"xAI API returned HTTP {res.status_code}: {res.text[:100]}",
                        provider_name="xAI Grok Gateway",
                        capabilities=[]
                    )
        except Exception as e:
            return ProviderHealth(
                status="DEGRADED",
                latency_ms=(time.time() - start_time) * 1000,
                message=f"Grok connectivity check failed: {str(e)}",
                provider_name="xAI Grok Gateway",
                capabilities=[]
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
                    raise RuntimeError("No choices returned from Grok API.")

                output_text = choices[0].get("message", {}).get("content", "").strip()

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
                    tokens_used=data.get("usage", {}).get("total_tokens", len(output_text.split())),
                    latency_ms=round(elapsed, 2)
                )
        except Exception as e:
            logger.error(f"Error in Grok generate: {e}")
            raise
