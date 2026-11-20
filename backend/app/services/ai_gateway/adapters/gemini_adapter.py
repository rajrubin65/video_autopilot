import asyncio
import json
import logging
import os
import time
from typing import Dict, Any, Optional, List
import httpx
from app.services.ai_gateway.base import LLMProvider, ProviderHealth, LLMResponse, ModelInfo

logger = logging.getLogger("creator_studio.gemini_adapter")

class GeminiAPIAdapter(LLMProvider):
    """
    Direct Google Gemini REST API Adapter with live dynamic model discovery
    via `GET https://generativelanguage.googleapis.com/v1beta/models?key={api_key}`.
    """
    def __init__(self, api_key: Optional[str] = None, default_model: str = "gemini-2.0-flash", config: Optional[Dict[str, Any]] = None):
        super().__init__("gemini", config)
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY", "")
        self.default_model = default_model
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"
        self.supported_models = ["gemini-2.0-flash", "gemini-1.5-pro", "gemini-1.5-flash"]

    async def list_models(self) -> List[ModelInfo]:
        """
        Dynamically calls Google Gemini API endpoint:
        `GET https://generativelanguage.googleapis.com/v1beta/models?key={api_key}`
        """
        if not self.api_key:
            return self._fallback_models()

        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={self.api_key}"
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.get(url)
                if res.status_code == 200:
                    data = res.json()
                    raw_models = data.get("models", [])
                    models: List[ModelInfo] = []
                    for item in raw_models:
                        methods = item.get("supportedGenerationMethods", [])
                        if "generateContent" not in methods:
                            continue

                        full_name = item.get("name", "")
                        clean_id = full_name.replace("models/", "")

                        if "gemini" not in clean_id.lower():
                            continue

                        models.append(ModelInfo(
                            id=clean_id,
                            display_name=item.get("displayName") or clean_id,
                            description=item.get("description", "Google Gemini multimodal LLM"),
                            context_window=item.get("inputTokenLimit"),
                            provider="gemini",
                            is_default=(clean_id == self.default_model)
                        ))

                    if models:
                        self.supported_models = [m.id for m in models]
                        return models
                else:
                    logger.warning(f"Gemini API returned status {res.status_code} when listing models: {res.text[:120]}")
        except Exception as e:
            logger.warning(f"Error calling Gemini models endpoint: {e}. Returning fallback models.")

        return self._fallback_models()

    def _fallback_models(self) -> List[ModelInfo]:
        defaults = [
            ("gemini-2.0-flash", "Gemini 2.0 Flash", "Next-gen high speed multimodal model with 1M context window", 1048576),
            ("gemini-1.5-pro", "Gemini 1.5 Pro", "Deep multimodal reasoning and multi-act script synthesis", 2097152),
            ("gemini-1.5-flash", "Gemini 1.5 Flash", "Lightweight ultra-low latency model for high-frequency queries", 1048576),
        ]
        return [
            ModelInfo(
                id=mid,
                display_name=dname,
                description=desc,
                context_window=cw,
                provider="gemini",
                is_default=(mid == self.default_model)
            ) for mid, dname, desc, cw in defaults
        ]

    async def health_check(self) -> ProviderHealth:
        start_time = time.time()
        if not self.api_key:
            return ProviderHealth(
                status="DEGRADED",
                latency_ms=0.0,
                message="Gemini API Key not set. Configure via .env or UI Settings.",
                provider_name="Google Gemini API",
                capabilities=["text-generation", "multimodal-reasoning"],
                available_models=self.supported_models
            )

        # Call live models API for authentication and connectivity verification
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={self.api_key}"
        try:
            async with httpx.AsyncClient(timeout=6.0) as client:
                res = await client.get(url)
                elapsed = (time.time() - start_time) * 1000
                if res.status_code == 200:
                    models = await self.list_models()
                    return ProviderHealth(
                        status="HEALTHY",
                        latency_ms=round(elapsed, 2),
                        message=f"Google Gemini API authenticated. Live models fetched: {len(models)}.",
                        provider_name="Google Gemini API",
                        capabilities=["text-generation", "structured-json", "video-scripting"],
                        available_models=[m.id for m in models]
                    )
                else:
                    return ProviderHealth(
                        status="DEGRADED",
                        latency_ms=round(elapsed, 2),
                        message=f"Gemini API returned HTTP {res.status_code}: {res.text[:100]}",
                        provider_name="Google Gemini API",
                        capabilities=[],
                        available_models=self.supported_models
                    )
        except Exception as e:
            return ProviderHealth(
                status="DEGRADED",
                latency_ms=(time.time() - start_time) * 1000,
                message=f"Connectivity check failed: {str(e)}",
                provider_name="Google Gemini API",
                capabilities=[],
                available_models=self.supported_models
            )

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> LLMResponse:
        options = options or {}
        model = options.get("model") or self.default_model
        start_time = time.time()

        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured.")

        url = f"{self.base_url}/{model}:generateContent?key={self.api_key}"

        contents = []
        if system_prompt:
            contents.append({"role": "user", "parts": [{"text": f"SYSTEM INSTRUCTION: {system_prompt}"}]})
            contents.append({"role": "model", "parts": [{"text": "Understood. I will strictly follow the instructions."}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": float(options.get("temperature", 0.7)),
                "maxOutputTokens": int(options.get("max_tokens", 4096)),
            }
        }

        try:
            async with httpx.AsyncClient(timeout=float(options.get("timeout", 45.0))) as client:
                res = await client.post(url, json=payload)
                elapsed = (time.time() - start_time) * 1000

                if res.status_code != 200:
                    raise RuntimeError(f"Gemini API error ({res.status_code}): {res.text}")

                data = res.json()
                candidates = data.get("candidates", [])
                if not candidates:
                    raise RuntimeError("No candidate response generated by Gemini.")

                parts = candidates[0].get("content", {}).get("parts", [])
                output_text = "".join([p.get("text", "") for p in parts]).strip()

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
                    provider="gemini",
                    model=model,
                    tokens_used=len(output_text.split()),
                    latency_ms=round(elapsed, 2)
                )
        except Exception as e:
            logger.error(f"Gemini generation failure: {e}")
            raise
