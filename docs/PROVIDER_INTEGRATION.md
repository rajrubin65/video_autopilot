# AI Provider Gateway & Integration Guide

The Creator Studio AI architecture enforces provider independence through the `AIGatewayRouter` and abstract interfaces (`LLMProvider`, `ImageProvider`, `VideoProvider`, `AudioProvider`).

---

## 1. Antigravity CLI Adapter (`antigravity_cli`)
- **Binary Resolution**: Automatically detects `ANTIGRAVITY_AGENTAPI_EXE`, `agy` in PATH, or `C:\Users\Rubin\.gemini\bin\agy.exe`.
- **Command Invocation**: Uses non-interactive execution via:
  ```powershell
  agy.exe -p "<prompt>" --model <model> --disable-slash-commands --output-format text
  ```
- **Supported Models**:
  - `gemini-3.8-flash-low` (Default: ultra-low latency, optimal for API workflows)
  - `gemini-3.8-flash-medium`
  - `gemini-3.8-flash-high`
  - `claude-sonnet-4-6`
  - `claude-opus-4-6-thinking`
  - `gpt-oss-120b-medium`
- **Security**: Invoked via `asyncio.create_subprocess_exec` with tokenized arguments. Zero shell interpolation or command injection risk.
- **Health Check**: Automated verification using `agy.exe --version`.

---

## 2. Google Gemini REST Adapter (`gemini`)
- **Integration**: Direct asynchronous HTTP client to Google Generative AI REST endpoints.
- **Endpoint**: `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent`
- **Supported Models**:
  - `gemini-2.0-flash`
  - `gemini-1.5-pro`
  - `gemini-1.5-flash`
- **Configuration**: API key configured via environment variable `GEMINI_API_KEY` or dynamically through the Settings / Providers UI.

---

## 3. xAI Grok REST Adapter (`grok`)
- **Integration**: Direct asynchronous HTTP client to xAI OpenAI-compatible API.
- **Endpoint**: `https://api.x.ai/v1/chat/completions`
- **Supported Models**:
  - `grok-2-latest`
  - `grok-2-mini`
  - `grok-vision-beta`
- **Configuration**: API key configured via `GROK_API_KEY` or through the Settings / Providers UI.

---

## 4. Provider Routing & Failover
- **Active Provider Switcher**: The active model can be changed instantly at runtime:
  - Via API: `POST /api/v1/providers/set-active` with `{"provider_key": "antigravity_cli" | "gemini" | "grok"}`
  - Via UI: Settings -> AI Providers tab with one-click radio toggle and live latency pings.
- **Graceful Failover**: If an upstream provider times out or exhausts quota, the router falls back safely to prevent pipeline downtime.

---

## 5. Media Modality Providers
- **Video & Image Synthesis**: Integrated local FFmpeg 9.0 and Pillow compositing for deterministic local previews and final MP4 rendering.
- **Audio Synthesis**: Local 16-bit PCM WAV harmonic generator and extensible cloud TTS adapter slots.
