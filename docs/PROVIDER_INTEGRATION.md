# AI Provider Gateway & Integration Guide

The Creator Studio AI architecture enforces provider independence through the `AIGatewayRouter` and abstract interfaces (`LLMProvider`, `ImageProvider`, `VideoProvider`, `AudioProvider`).

## 1. Antigravity CLI Adapter (`antigravity_cli`)
- **Invocation**: Uses `asyncio.create_subprocess_exec` with tokenized argument lists (`["agy", "run", "--prompt", ...]`).
- **Security**: No shell interpolation; prompts cannot break execution boundaries.
- **Health Check**: Runs `agy --version` with a 5-second timeout.
- **Failover**: If the CLI is not found or fails, the router triggers an explicit, logged fallback to the mock adapter.

## 2. Deterministic Mock Studio Adapter (`mock_ai_studio`)
- **Purpose**: Enables full offline development, automated testing, and CI/CD pipelines without paid API quotas.
- **Capabilities**:
  - **LLM**: Generates rich JSON containing multi-act scripts, hooks, and prompt refinements.
  - **Image**: Generates 720p dark studio preview frames via Pillow.
  - **Audio**: Generates valid 16-bit PCM WAV audio files with harmonic cadence.
  - **Video**: Renders valid MP4 clips via local FFmpeg.

## 3. Adding New Providers
Implement the corresponding ABC interface in `app/services/ai_gateway/adapters/` and register it with the router:
```python
from app.services.ai_gateway.base import LLMProvider, LLMResponse

class CustomProvider(LLMProvider):
    async def generate(self, prompt: str, system_prompt: str = None, options: dict = None) -> LLMResponse:
        ...
```
Register in `AIGatewayRouter`:
```python
router.register_llm_provider("my_provider", CustomProvider())
```
