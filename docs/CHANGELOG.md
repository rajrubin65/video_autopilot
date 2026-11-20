# Changelog

## [1.0.0] - 2026-11-21
### Added
- **Core Architecture**:
  - FastAPI backend with modular routers and SQLite WAL mode persistence.
  - 24 SQLAlchemy entities encompassing users, channels, trends, scripts, video projects, scenes, assets, and rules.
  - WebSocket connection manager for live progress notifications.
- **YouTube Studio Design Language**:
  - Exact YouTube Studio dark palette: `#0F0F0F` background, `#1F1F1F` card surface, `#FF0000` brand red.
  - YouTube search bar, category chips, video duration badge, and velocity indicators.
- **AI Provider Gateway**:
  - Abstract interfaces for LLM, Image, Video, and Audio modalities.
  - Safe subprocess adapter for the Antigravity CLI (`agy`).
  - High-fidelity deterministic mock adapter generating real images (Pillow) and audio (PCM WAV).
- **Video Directing & FFmpeg 9.0 Media Processor**:
  - Scene-to-MP4 clip generation.
  - Multi-scene concat demuxing into master 1080p MP4.
  - Video Editor multi-track preview with timecode.
