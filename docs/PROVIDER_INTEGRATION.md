# AI Provider Gateway & Integration Guide

The Creator Studio AI architecture enforces provider independence through the `AIGatewayRouter` and abstract interfaces (`LLMProvider`, `ImageProvider`, `VideoProvider`, `AudioProvider`).

---

## 1. Dynamic Live Model Discovery

Instead of static model lists, models are dynamically queried directly from the upstream service APIs and CLI tools:

| Provider | Live Model Discovery Method | Endpoint / Command |
| :--- | :--- | :--- |
| **Antigravity CLI** (`antigravity_cli`) | Subprocess execution | `agy.exe models` |
| **Google Gemini API** (`gemini`) | REST API | `GET https://generativelanguage.googleapis.com/v1beta/models?key={api_key}` |
| **xAI Grok API** (`grok`) | REST API | `GET https://api.x.ai/v1/models` (`Bearer {api_key}`) |

### Endpoints
- `GET /api/v1/providers/models`: Concurrently queries all configured providers and returns the live model catalog.
- `GET /api/v1/providers/{provider_key}/models`: Queries live models for the specified provider.
- `POST /api/v1/providers/set-active-model`: Sets the active model for a provider:
  ```json
  {
    "provider_key": "gemini",
    "model_id": "gemini-2.0-flash"
  }
  ```

---

## 2. Antigravity CLI Adapter (`antigravity_cli`)
- **Binary Resolution**: Automatically detects `ANTIGRAVITY_AGENTAPI_EXE`, `agy` in PATH, or `C:\Users\Rubin\.gemini\bin\agy.exe`.
- **Live Model Listing**: Runs `agy.exe models` to discover active model weights.
- **Command Invocation**: Uses non-interactive execution via:
  ```powershell
  agy.exe -p "<prompt>" --model <model> --disable-slash-commands --output-format text
  ```
- **Discovered Models**:
  - `gemini-3.8-flash-low` (Default: ultra-low latency, optimal for API workflows)
  - `gemini-3.8-flash-medium`
  - `gemini-3.8-flash-high`
  - `claude-sonnet-4-6`
  - `claude-opus-4-6-thinking`
  - `gpt-oss-120b-medium`
- **Security**: Invoked via `asyncio.create_subprocess_exec` with tokenized arguments. Zero shell interpolation or command injection risk.
- **Health Check**: Automated verification using `agy.exe --version`.

---

## 3. Google Gemini REST Adapter (`gemini`)
- **Live Model Listing**: Calls `https://generativelanguage.googleapis.com/v1beta/models?key={api_key}` and filters models supporting `generateContent`.
- **Generation Endpoint**: `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent`
- **Configuration**: API key configured via environment variable `GEMINI_API_KEY` or dynamically through the Settings / Providers UI (`POST /api/v1/providers/configure`).

---

## 4. xAI Grok REST Adapter (`grok`)
- **Live Model Listing**: Calls `GET https://api.x.ai/v1/models` with `Bearer {api_key}`.
- **Generation Endpoint**: `https://api.x.ai/v1/chat/completions`
- **Configuration**: API key configured via `GROK_API_KEY` or through the Settings / Providers UI.

---

## 5. Provider Routing & Failover
- **Active Provider Switcher**: The active model can be changed instantly at runtime:
  - Via API: `POST /api/v1/providers/set-active` with `{"provider_key": "antigravity_cli" | "gemini" | "grok"}`
  - Via UI: Settings -> AI Providers tab with one-click radio toggle and live latency pings.
- **Graceful Failover**: If an upstream provider times out or exhausts quota, the router falls back safely to prevent pipeline downtime.
