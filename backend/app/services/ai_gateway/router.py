import logging
from typing import Dict, Any, Optional
from app.services.ai_gateway.base import (
    BaseAIProvider, LLMProvider, ImageProvider, VideoProvider, AudioProvider,
    LLMResponse, ImageResponse, VideoResponse, AudioResponse, ProviderHealth
)
from app.services.ai_gateway.adapters.antigravity_cli import AntigravityCLIAdapter
from app.services.ai_gateway.adapters.gemini_adapter import GeminiAPIAdapter
from app.services.ai_gateway.adapters.grok_adapter import GrokAPIAdapter
from app.services.ai_gateway.adapters.mock_adapter import MockAIAdapter

logger = logging.getLogger("creator_studio.ai_router")

class AIGatewayRouter:
    """
    Central AI Provider Gateway.
    Integrates Antigravity CLI, Google Gemini, xAI Grok, and offline development fallback.
    Supports dynamic active provider switching and capability routing.
    """
    def __init__(self):
        # Native & Cloud Adapters
        self.cli_adapter = AntigravityCLIAdapter()
        self.gemini_adapter = GeminiAPIAdapter()
        self.grok_adapter = GrokAPIAdapter()
        self.mock_adapter = MockAIAdapter()

        # Primary Active Provider
        self.active_llm_provider: str = "antigravity_cli"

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
            "mock": self.mock_adapter,
        }

    def set_active_provider(self, key: str) -> bool:
        if key in self.llm_providers:
            self.active_llm_provider = key
            logger.info(f"Active LLM provider switched to: '{key}'")
            return True
        return False

    def update_provider_key(self, provider_key: str, key_val: str):
        if provider_key == "gemini":
            self.gemini_adapter.api_key = key_val
        elif provider_key == "grok":
            self.grok_adapter.api_key = key_val

    async def get_all_health(self) -> Dict[str, ProviderHealth]:
        return {
            "antigravity_cli": await self.cli_adapter.health_check(),
            "gemini": await self.gemini_adapter.health_check(),
            "grok": await self.grok_adapter.health_check(),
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

        provider = self.llm_providers.get(provider_key) or self.cli_adapter

        try:
            logger.info(f"Dispatching LLM prompt to provider '{provider_key}' (task='{task}')...")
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
        provider_key = preferred_provider or "mock"
        provider = self.audio_providers.get(provider_key, self.mock_adapter)
        return await provider.generate_audio(text, voice_id, options)

ai_router = AIGatewayRouter()
