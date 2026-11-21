import asyncio
import logging
from typing import Dict, Any, Optional, List
from app.services.ai_gateway.base import (
    BaseAIProvider, LLMProvider, ImageProvider, VideoProvider, AudioProvider,
    LLMResponse, ImageResponse, VideoResponse, AudioResponse, ProviderHealth, ModelInfo
)
from app.services.ai_gateway.adapters.antigravity_cli import AntigravityCLIAdapter
from app.services.ai_gateway.adapters.gemini_adapter import GeminiAPIAdapter
from app.services.ai_gateway.adapters.grok_adapter import GrokAPIAdapter
from app.services.ai_gateway.adapters.mock_adapter import MockAIAdapter
from app.services.ai_gateway.adapters.edge_tts_adapter import EdgeTTSAdapter

logger = logging.getLogger("creator_studio.ai_router")

class AIGatewayRouter:
    """
    Central AI Provider Gateway.
    Integrates Antigravity CLI, Google Gemini, xAI Grok, and offline development fallback.
    Supports dynamic live model discovery via service APIs and CLI, active provider switching,
    and capability routing.
    """
    def __init__(self):
        # Native & Cloud Adapters
        self.cli_adapter = AntigravityCLIAdapter()
        self.gemini_adapter = GeminiAPIAdapter()
        self.grok_adapter = GrokAPIAdapter()
        self.mock_adapter = MockAIAdapter()
        self.edge_tts_adapter = EdgeTTSAdapter()

        # Primary Active Provider
        self.active_llm_provider: str = "antigravity_cli"

        # Per-provider Active Model selections
        self.active_models: Dict[str, str] = {
            "antigravity_cli": "gemini-3.8-flash-low",
            "gemini": "gemini-2.0-flash",
            "grok": "grok-2-latest",
            "mock": "mock-studio-fast",
        }

        # LLM Provider Registry
        self.llm_providers: Dict[str, LLMProvider] = {
            "antigravity_cli": self.cli_adapter,
            "gemini": self.gemini_adapter,
            "grok": self.grok_adapter,
            "mock": self.mock_adapter,
        }

        # Media Modality Registries
        self.image_providers: Dict[str, ImageProvider] = {
            "mock": self.mock_adapter,
        }
        self.video_providers: Dict[str, VideoProvider] = {
            "mock": self.mock_adapter,
        }
        self.audio_providers: Dict[str, AudioProvider] = {
            "edge_tts": self.edge_tts_adapter,
            "mock": self.mock_adapter,
        }

    def set_active_provider(self, key: str) -> bool:
        if key in self.llm_providers:
            self.active_llm_provider = key
            logger.info(f"Active LLM provider switched to: '{key}'")
            return True
        return False

    def set_active_model(self, provider_key: str, model_id: str) -> bool:
        if provider_key in self.llm_providers:
            self.active_models[provider_key] = model_id
            adapter = self.llm_providers[provider_key]
            if hasattr(adapter, "default_model"):
                adapter.default_model = model_id
            logger.info(f"Active model for '{provider_key}' updated to: '{model_id}'")
            return True
        return False

    def get_active_model(self, provider_key: str) -> str:
        return self.active_models.get(provider_key, "")

    def update_provider_key(self, provider_key: str, key_val: str):
        if provider_key == "gemini":
            self.gemini_adapter.api_key = key_val
        elif provider_key == "grok":
            self.grok_adapter.api_key = key_val

    async def list_models(self, provider_key: Optional[str] = None) -> Dict[str, List[ModelInfo]]:
        """
        Dynamically calls the underlying service API (Gemini/Grok) or CLI (Antigravity)
        to fetch current real-time models.
        """
        if provider_key:
            if provider_key not in self.llm_providers:
                return {}
            provider = self.llm_providers[provider_key]
            models = await provider.list_models()
            # Mark currently chosen active model
            chosen = self.active_models.get(provider_key)
            for m in models:
                m.is_default = (m.id == chosen)
            return {provider_key: models}

        # Query all providers concurrently
        keys = list(self.llm_providers.keys())
        tasks = [self.llm_providers[k].list_models() for k in keys]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        all_models: Dict[str, List[ModelInfo]] = {}
        for k, res in zip(keys, results):
            if isinstance(res, Exception):
                logger.warning(f"Error fetching models for '{k}': {res}")
                all_models[k] = []
            else:
                chosen = self.active_models.get(k)
                for m in res:
                    m.is_default = (m.id == chosen)
                all_models[k] = res

        return all_models

    async def get_all_health(self) -> Dict[str, ProviderHealth]:
        return {
            "antigravity_cli": await self.cli_adapter.health_check(),
            "gemini": await self.gemini_adapter.health_check(),
            "grok": await self.grok_adapter.health_check(),
            "edge_tts": await self.edge_tts_adapter.health_check(),
            "mock": await self.mock_adapter.health_check(),
        }

    async def route_llm(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        task: str = "general",
        preferred_provider: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> LLMResponse:
        options = options or {}
        options["task"] = task
        provider_key = preferred_provider or self.active_llm_provider

        # Default model for chosen provider if not specified in options
        if not options.get("model"):
            options["model"] = self.active_models.get(provider_key)

        provider = self.llm_providers.get(provider_key) or self.cli_adapter

        try:
            logger.info(f"Dispatching LLM prompt to provider '{provider_key}' (model='{options.get('model')}', task='{task}')...")
            return await provider.generate(prompt, system_prompt, options)
        except Exception as e:
            logger.warning(f"Provider '{provider_key}' encountered error: {e}. Executing explicit failover to Mock Adapter.")
            if provider != self.mock_adapter:
                return await self.mock_adapter.generate(prompt, system_prompt, options)
            raise

    async def route_image(self, prompt: str, preferred_provider: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> ImageResponse:
        provider_key = preferred_provider or "mock"
        provider = self.image_providers.get(provider_key, self.mock_adapter)
        return await provider.generate_image(prompt, options)

    async def route_video(self, prompt: str, preferred_provider: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> VideoResponse:
        provider_key = preferred_provider or "mock"
        provider = self.video_providers.get(provider_key, self.mock_adapter)
        return await provider.generate_video(prompt, options)

    async def route_audio(self, text: str, voice_id: Optional[str] = None, preferred_provider: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> AudioResponse:
        provider_key = preferred_provider or "edge_tts"
        provider = self.audio_providers.get(provider_key, self.edge_tts_adapter)
        try:
            return await provider.generate_audio(text, voice_id, options)
        except Exception as e:
            logger.warning(f"Audio provider '{provider_key}' failed ({e}). Falling back to mock audio generator.")
            return await self.mock_adapter.generate_audio(text, voice_id, options)

ai_router = AIGatewayRouter()
