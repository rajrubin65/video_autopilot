# System Architecture: Creator Studio AI

## 1. Architectural Philosophy
Creator Studio AI follows Clean Architecture and SOLID design principles. The platform is decoupled across four distinct layers:

1. **Presentation Layer**: A pixel-perfect implementation of the **YouTube Studio Dark Theme** built with React 18, Tailwind CSS, Lucide icons, and Zustand for centralized state.
2. **API & Realtime Gateway**: FastAPI with Pydantic v2 schemas, CORS middleware, static file streaming for generated media, and WebSockets for live job notifications.
3. **Domain & Service Layer**: Isolated orchestrators for Trend Intelligence, Script Deconstruction, Prompt Refinement, and FFmpeg Media Composition.
4. **AI Gateway Layer**: Provider-agnostic abstraction that shields application business logic from vendor lock-in.

```
                      +---------------------------------------+
                      |     React 18 + TypeScript Client      |
                      |   (YouTube Studio Dark Theme UI)      |
                      +-------------------+-------------------+
                                          | REST / WebSocket
                      +-------------------v-------------------+
                      |      FastAPI Application Gateway      |
                      +-------------------+-------------------+
                                          |
               +--------------------------+--------------------------+
               |                          |                          |
    +----------v---------+     +----------v---------+     +----------v---------+
    |   Trend Service    |     |   Script Service   |     |   Video Service    |
    | (YouTube Scorer)   |     | (Narrative Engine) |     |  (FFmpeg & Scene)  |
    +----------+---------+     +----------+---------+     +----------+---------+
               |                          |                          |
               +--------------------------+--------------------------+
                                          |
                      +-------------------v-------------------+
                      |       Modular AI Provider Gateway     |
                      |    (Capability Routing & Fallbacks)   |
                      +----+-----------------------------+----+
                           |                             |
              +------------v-------------+  +------------v-------------+
              | Antigravity CLI Adapter  |  |   Deterministic Mock      |
              |     (Safe Subprocess)    |  |     (Offline Engine)     |
              +--------------------------+  +--------------------------+
```

## 2. Media Processing & FFmpeg Engine
The `FFmpegMediaProcessor` wrapper handles:
- **Scene Clip Synthesis**: Binds synthesized voiceover WAV and scene visual JPG into an MP4 clip with `-shortest` synchronization.
- **Concat Demuxer**: Assembles disparate scene clips into a single master video container.
- **Thumbnail Generation**: Extracts frame capture at timestamp `00:00:01`.
- **Zero Binary Bloat in DB**: SQLite stores only storage URI paths (`/storage/media/...`, `/storage/exports/...`).

## 3. Database Persistence
- **Engine**: SQLite 3 with Write-Ahead Logging (`PRAGMA journal_mode=WAL`) and `PRAGMA foreign_keys=ON`.
- **ORM**: SQLAlchemy 2.0 with UUID primary keys and timestamp tracking.
- **Postgres Ready**: Compatible with PostgreSQL without model changes.
