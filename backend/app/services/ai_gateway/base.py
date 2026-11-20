from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field

class ModelInfo(BaseModel):
    id: str
    display_name: str
    description: Optional[str] = None
    context_window: Optional[int] = None
    provider: str
    is_default: bool = False


class ProviderHealth(BaseModel):
    status: str = "HEALTHY"  # HEALTHY, DEGRADED, OFFLINE
    latency_ms: float = 0.0
    message: str = "Operating normally"
    provider_name: str
    capabilities: List[str] = Field(default_factory=list)
    available_models: List[str] = Field(default_factory=list)


class LLMResponse(BaseModel):
    content: str
    structured_data: Optional[Dict[str, Any]] = None
    provider: str
    model: str
    tokens_used: int = 0
    latency_ms: float = 0.0


class ImageResponse(BaseModel):
    image_url: str
    file_path: Optional[str] = None
    prompt_used: str
    provider: str
    model: str


class VideoResponse(BaseModel):
    video_url: str
    file_path: Optional[str] = None
    duration_seconds: float = 5.0
    provider: str
    model: str
    status: str = "COMPLETED"


class AudioResponse(BaseModel):
    audio_url: str
    file_path: Optional[str] = None
    duration_seconds: float = 5.0
    provider: str
    model: str


class BaseAIProvider(ABC):
    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.config = config or {}

    @abstractmethod
    async def health_check(self) -> ProviderHealth:
        pass


class LLMProvider(BaseAIProvider):
    @abstractmethod
    async def generate(self, prompt: str, system_prompt: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> LLMResponse:
        pass

    async def list_models(self) -> List[ModelInfo]:
        """Fetch live models directly from the service API or CLI."""
        return []


class ImageProvider(BaseAIProvider):
    @abstractmethod
    async def generate_image(self, prompt: str, options: Optional[Dict[str, Any]] = None) -> ImageResponse:
        pass


class VideoProvider(BaseAIProvider):
    @abstractmethod
    async def generate_video(self, prompt: str, options: Optional[Dict[str, Any]] = None) -> VideoResponse:
        pass

    @abstractmethod
    async def get_job_status(self, job_id: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    async def cancel_job(self, job_id: str) -> bool:
        pass


class AudioProvider(BaseAIProvider):
    @abstractmethod
    async def generate_audio(self, text: str, voice_id: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> AudioResponse:
        pass
