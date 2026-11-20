import logging
from typing import Dict, Any, Optional
from app.services.ai_gateway.base import (
    BaseAIProvider, LLMProvider, ImageProvider, VideoProvider, AudioProvider,
    LLMResponse, ImageResponse, VideoResponse, AudioResponse, ProviderHealth
)
from app.services.ai_gateway.adapters.mock_adapter import MockAIAdapter
from app.services.ai_gateway.adapters.antigravity_cli import AntigravityCLIAdapter

logger = logging.getLogger("creator_studio.ai_router")

class AIGatewayRouter:
    """
    Central, provider-independent AI Gateway Router.
    Routes requests according to capability, task type, and configured defaults.
    Implements explicit fallbacks, structured logging, and health checking.
    """
    def __init__(self):
        self.mock_adapter = MockAIAdapter()
        self.cli_adapter = AntigravityCLIAdapter()
        
        # Provider Registry
        self.llm_providers: Dict[str, LLMProvider] = {
            "mock": self.mock_adapter,
            "antigravity_cli": self.cli_adapter,
        }
        self.image_providers: Dict[str, ImageProvider] = {
            "mock": self.mock_adapter,
        }
        self.video_providers: Dict[str, VideoProvider] = {
            "mock": self.mock_adapter,
        }
        self.audio_providers: Dict[str, AudioProvider] = {
            "mock": self.mock_adapter,
        }

    def register_llm_provider(self, key: str, provider: LLMProvider):
        self.llm_providers[key] = provider

    def register_image_provider(self, key: str, provider: ImageProvider):
        self.image_providers[key] = provider

    def register_video_provider(self, key: str, provider: VideoProvider):
        self.video_providers[key] = provider

    def register_audio_provider(self, key: str, provider: AudioProvider):
        self.audio_providers[key] = provider

    async def get_all_health(self) -> Dict[str, ProviderHealth]:
        healths = {}
        for key, p in self.llm_providers.items():
            healths[f"llm_{key}"] = await p.health_check()
        for key, p in self.image_providers.items():
            healths[f"image_{key}"] = await p.health_check()
        for key, p in self.video_providers.items():
            healths[f"video_{key}"] = await p.health_check()
        for key, p in self.audio_providers.items():
            healths[f"audio_{key}"] = await p.health_check()
        return healths

    async def route_llm(self, prompt: str, system_prompt: Optional[str] = None, task: str = "general", preferred_provider: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> LLMResponse:
        options = options or {}
        options["task"] = task
        provider_key = preferred_provider or "mock"

        # Check if requested provider exists
        provider = self.llm_providers.get(provider_key)
        if not provider:
            logger.warning(f"Requested LLM provider '{provider_key}' not found, falling back to mock provider.")
            provider = self.mock_adapter

        try:
            return await provider.generate(prompt, system_prompt, options)
        except Exception as e:
            logger.error(f"Provider '{provider_key}' failed: {e}. Executing explicit fallback to mock provider.")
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

# Global router singleton
ai_router = AIGatewayRouter()
