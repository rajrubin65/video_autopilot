# Creator Studio AI: AI Creator Intelligence & Video Production Platform

An enterprise-grade, modular creator operating system designed with the exact **YouTube Studio Dark Theme** aesthetic (`#0F0F0F`, `#1F1F1F`, `#FF0000`). It unifies trending video intelligence, psychological hook deconstruction, multi-act narrative script generation, multi-modal AI directorship, and local FFmpeg 9.0 master video composition.

---

## 🚀 Key Modules & Capabilities

1. **Trend Intelligence (`/trends`)**
   - Live YouTube trending content discovery engine.
   - Algorithmic Trend Scoring (`Score = (Velocity^0.45) * EngagementMultiplier * Recency`).
   - YouTube Studio metadata cards with duration badges, view-count dot separation, and velocity indicators.
   - AI viral strategy analysis: Opening Hook breakdown, Storytelling structure, Emotional Triggers, and Creator recommendations.
   - One-click **"Create Content From This Trend"** pipeline transferring context into the Script Lab.

2. **Script Generation Lab (`/scripts`)**
   - Multi-entry workflow: Starting from a trend, custom prompt, or topic.
   - Channel brand voice & constraint injection.
   - Decomposes scripts into modular scenes: Narration, Dialogue, Visual Direction, On-Screen Text, SFX, BGM, and Transitions.
   - Inline script approval and seamless transfer to the Video Generation Lab.

3. **Video Generation Lab (`/video-lab`)**
   - **Script to Video**: Preserves scene structure, synthesizes visuals and narration voiceover.
   - **Prompt to Video**: Dedicated AI Prompt Refinement Assistant taking raw ideas and generating cinematic 8K volumetric lighting prompts with camera dynamics.
   - Scene Manager with generation status, individual scene regeneration, and preview.
   - **FFmpeg Master Composition**: Automatically concatenates clips, burns text overlays, mixes audio cadence, and renders master 1080p MP4.

4. **Video Editor & Timeline (`/editor`)**
   - Multi-track visual timeline: Scene track, Narration audio waveform track, and subtitle indicators.
   - HTML5 video playback with timecode and single-click master export.

5. **AI Provider Gateway (`/providers`)**
   - Provider-independent abstraction layer (`LLMProvider`, `ImageProvider`, `VideoProvider`, `AudioProvider`).
   - Isolated **Antigravity CLI Adapter** with safe subprocess argument passing (no raw shell concatenation).
   - High-fidelity **Deterministic Mock Studio Adapter** for complete offline testing and automated verification.
   - Health check monitors and latency benchmarking.

6. **Scheduler & Automation (`/scheduler`)**
   - Persistent APScheduler background tasks.
   - IF-THEN automation rules (e.g. IF trend velocity > threshold THEN generate draft script).

7. **Character & Voice Studio (`/assets`)**
   - Persistent character profiles with visual style seeds.
   - Voice profile manager with cadence and accent settings.

8. **Publishing & Analytics (`/publishing`, `/analytics`)**
   - Human-in-the-loop approval gate preventing accidental publishing.
   - Trend velocity analytics and production acceleration benchmarks.

---

## 🛠️ Technology Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS (YouTube Studio palette), Lucide icons, Zustand, TanStack Query, React Router v6.
- **Backend**: Python 3.11+, FastAPI, SQLAlchemy 2.x, Pydantic v2, SQLite WAL mode with foreign keys, APScheduler, WebSockets.
- **Media Processing**: FFmpeg 9.0, Pillow.
- **Testing**: Pytest, Pytest-Asyncio.

---

## ⚡ Quick Start

### 1. Backend Setup
```bash
# In project root
uv venv backend/.venv
uv pip install -r backend/requirements.txt --python backend/.venv/Scripts/python.exe

# Run backend server directly with main.py:
.\backend\.venv\Scripts\python.exe backend/main.py
# Or if your venv is activated:
python backend/main.py
```

### 2. Frontend Setup
```bash
cd frontend
npm.cmd install
npm.cmd run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.

### 3. Run Automated Tests
```bash
$env:PYTHONPATH="backend"
.\backend\.venv\Scripts\pytest.exe backend/tests/ -v
```

---

## 📁 System Architecture
See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and [`docs/DATABASE_SCHEMA.md`](docs/DATABASE_SCHEMA.md) for full system designs.
