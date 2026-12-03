# Video Autopilot (Creator Studio AI)

An end-to-end **Autonomous AI Video Production & Publishing Platform** built with **FastAPI**, **React/TypeScript**, **Playwright**, **EdgeTTS**, and **FFmpeg**. Designed with a YouTube Studio-inspired dark UI, it automates everything from live trend & news discovery to multi-scene 2D animated video rendering, viral thumbnail generation, Human-in-the-Loop (HIL) review, and direct publishing to **YouTube** and **Instagram Reels**.

---

## Key Capabilities

1. **Automated Video Pipelines (`/pipelines`)**
   - **Multi-Source Live Data Fetching**: Concurrently fetches and deduplicates trending stories from **Hacker News**, **Google News RSS**, **GitHub Open-Source Repositories**, and **YouTube Trends**.
   - **Scheduled & On-Demand Execution**: Powered by `APScheduler` (`CRON`, `INTERVAL`, or `MANUAL`) running in isolated background worker threads so the UI stays 100% responsive during renders.
   - **Daily Batch Support (`videos_per_run`)**: Generate and publish multiple distinct videos per scheduled trigger (e.g., 2 viral Shorts/day).
   - **Automated Viral Thumbnail Generation**: Uses Pillow to compose high-contrast 16:9 / 9:16 thumbnails with multilingual typography (`NirmalaB.ttf` / Latin & Malayalam) and uploads them directly via YouTube `thumbnails/set`.
   - **HIL vs. Auto-Approve Gates**: Pause runs at `AWAITING_APPROVAL` for human video/title/description review, or auto-publish directly.
   - **Direct Platform Publishing**:
     - **YouTube Data API v3**: OAuth 2.0 refresh token flow + resumable `.mp4` upload + custom thumbnail upload.
     - **Instagram Graph API (v21.0)**: Reels resumable binary upload via `rupload.facebook.com`.

2. **Live Trend Intelligence (`/trends`)**
   - Real-time YouTube trend discovery and direct URL import (`watch?v=`, `youtu.be/`, `/shorts/`).
   - Algorithmic velocity scoring and AI viral strategy deconstruction (opening hooks, storytelling technique, emotional triggers).

3. **Multi-Mode Script Generation Lab (`/scripts`)**
   - Supports **Story Mode** (character-driven narrative arc), **Clone Mode** (mirrors a reference YouTube trend's exact hook, pacing, and presentation), **Documentary**, **Cinematic**, and **Technical Deep-Dive**.
   - Multilingual script generation (English & Malayalam `ml`) with duration-scaled scene counts (Shorts `60s` up to `10 min` Long-form).
   - Persistent background generation state across route switches via Zustand.

4. **2D Generative Video Engine (`/video-lab`) & Video Manager (`/videos`)**
   - **99+ Visual Styles**: Includes *Swiss Motion Graphics*, *Stick Explainer (2D Character)*, *Papermorph Cutout*, and *Lemo-Opuscar* style presets.
   - **Bespoke HTML5 Canvas/SVG Scene Director**: Renders animated 2D scenes with camera movement, parallax, and consistent `master_theme` across all scenes, captured via Playwright and encoded with FFmpeg.
   - **Neural Voiceovers & Situational SoundFX**: EdgeTTS neural narration muxed with FFmpeg `lavfi` ambient soundscapes (wind, cavern, cosmic drone, studio hum, urban ambience).
   - **Generated Video Manager**: Search, filter, play, download, delete, inspect **Script & Scenes**, or jump directly into **Script Generation Lab**.

5. **Centralized Markdown Prompt Control Center & Desktop Alerts (`/settings`)**
   - Edit all 18+ system prompts in **Markdown** across 6 categories (**Presentation Styles**, **Hook Making**, **Tone & Story Modes**, **Script Generation**, **Visual & Scene Direction**, **Trend & Idea Intelligence**) with live preview, variable chips, and one-click reset to default.
   - Persistent OS **Desktop Push Notifications** (`requireInteraction: true`) + in-app confirmation toast when renders complete or pipelines await HIL approval.

---

## Project Skeleton

```text
VideoAgent/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/        # REST routes (trends, scripts, video_lab, pipelines, prompts, scheduler, publishing)
│   │   ├── core/                    # Config, SQLite WAL database, logging
│   │   ├── models/                  # SQLAlchemy ORM models (VideoPipeline, PipelineRun, Script, VideoProject, PromptProfile, etc.)
│   │   ├── schemas/                 # Pydantic v2 request/response schemas
│   │   ├── services/
│   │   │   ├── ai_gateway/          # LLM/Audio/Image router + Antigravity CLI, EdgeTTS, Gemini, Grok, Mock adapters
│   │   │   ├── media/               # GenerativeSceneDirector, PuppetVideoRenderer, Papermorph, SoundFXEngine, FFmpeg Processor
│   │   │   ├── pipeline_data_fetcher.py
│   │   │   ├── pipeline_service.py
│   │   │   ├── platform_publisher.py
│   │   │   ├── prompt_registry.py
│   │   │   ├── script_service.py
│   │   │   ├── trend_service.py
│   │   │   └── video_service.py
│   │   └── main.py                  # FastAPI app, lifespan migrations, APScheduler startup
│   ├── tests/                       # Pytest test suite
│   ├── main.py                      # Uvicorn entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/layout/       # Header (live notifications), Sidebar, MainLayout (desktop alerts)
│   │   ├── pages/
│   │   │   ├── Pipelines/           # VideoPipelinePage (tabbed wizard, HIL queue, run logs, OAuth connections)
│   │   │   ├── Scripts/             # ScriptsPage (Story Mode, Clone, persistent generation)
│   │   │   ├── Settings/            # SettingsPage (Markdown Prompt Control Center, Desktop Notifications, System)
│   │   │   ├── Trends/              # TrendsPage (live search, URL import, viral analysis)
│   │   │   ├── VideoLab/            # VideoLabPage (scene generation, 99+ style previews, master render)
│   │   │   └── Videos/              # VideosPage (library search, player, Script & Scenes modal)
│   │   ├── services/api.ts          # Typed API client
│   │   ├── store/useStudioStore.ts  # Zustand global state
│   │   └── types/index.ts           # TypeScript interfaces
│   └── package.json
├── docs/                            # Architecture & schema documentation
├── docker-compose.yml               # Multi-container Backend + Frontend setup
├── Dockerfile.backend
├── Dockerfile.frontend
└── .env.example
```

---

## Technology Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic v2, SQLite (WAL mode), APScheduler, `httpx`, `yt-dlp`, `edge-tts`, Playwright, Pillow, FFmpeg.
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Zustand, React Router v6, Lucide Icons.

---

## Setup & Installation

### Option 1: Docker Compose Setup
1. **Clone the repository**:
   ```bash
   git clone https://github.com/rajrubin65/video_autopilot.git
   cd video_autopilot
   git checkout develop
   ```
2. **Create environment file** (optional):
   ```bash
   cp .env.example .env
   ```
3. **Build and run containers**:
   ```bash
   docker compose up --build
   ```
   - **Frontend UI**: [http://localhost:5173](http://localhost:5173)
   - **Backend API & Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

### Option 2: Local Development Setup

#### Prerequisites
- **Python 3.11+**
- **Node.js 18+** & `npm`
- **FFmpeg** installed and available in system `PATH`
- **Playwright Chromium** (for 2D HTML5 Canvas/SVG video rendering)

#### 1. Backend Setup
```bash
# Create virtual environment and install dependencies
python -m venv backend/.venv
# Windows:
backend\.venv\Scripts\pip install -r backend/requirements.txt
backend\.venv\Scripts\playwright install chromium
# macOS/Linux:
# source backend/.venv/bin/activate && pip install -r backend/requirements.txt && playwright install chromium

# Start the FastAPI server (port 8000)
backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

#### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.

#### 3. Run Automated Tests
```bash
# Windows PowerShell:
$env:PYTHONPATH="backend"
.\backend\.venv\Scripts\pytest.exe backend/tests/ -v
```

---

## Security Note
- Local SQLite databases (`*.db`), `.env` files, rendered media (`storage/`), and OAuth credentials are excluded via `.gitignore`.
- YouTube OAuth (`Client ID`, `Client Secret`, `Refresh Token`) and Instagram Graph API tokens are configured at runtime via the **Video Pipeline -> Connect YouTube / Instagram** UI and stored only in your local database.
