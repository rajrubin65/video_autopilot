import logging
import sys

# Configure Windows asyncio event loop policy for the entire application
if sys.platform == "win32":
    import asyncio
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    except Exception:
        pass

from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings, STORAGE_DIR
from app.core.logging import setup_logging
from app.core.database import engine, Base, SessionLocal
from app.api.v1.api import api_router
from app.api.websockets import ws_manager
from app.models.entities import Channel, Trend
from app.services.trend_service import trend_service

setup_logging()
logger = logging.getLogger("creator_studio.main")

# Ensure all database tables exist on startup
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing Creator Studio database tables & WAL mode...")
    Base.metadata.create_all(bind=engine)
    
    # Safe additive column migration for existing SQLite databases
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            migrations = {
                "video_projects": [
                    ("language", "VARCHAR(20) DEFAULT 'en'"),
                    ("voice_id", "VARCHAR(100)"),
                    ("master_theme", "JSON"),
                ],
                "video_scenes": [
                    ("environment", "TEXT"),
                    ("action", "TEXT"),
                    ("camera_movement", "VARCHAR(255)"),
                ],
                "scripts": [
                    ("master_theme", "JSON"),
                ],
                "script_scenes": [
                    ("environment", "TEXT"),
                    ("action", "TEXT"),
                    ("camera_movement", "VARCHAR(255)"),
                ],
                "prompt_profiles": [
                    ("prompt_key", "VARCHAR(120)"),
                    ("description", "TEXT"),
                    ("default_template", "TEXT"),
                    ("is_active", "BOOLEAN DEFAULT 1"),
                ],
            }
            for table, cols_to_add in migrations.items():
                existing = [row[1] for row in conn.execute(text(f"PRAGMA table_info({table})")).fetchall()]
                for col_name, col_def in cols_to_add:
                    if col_name not in existing:
                        conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_def}"))
            conn.execute(text("UPDATE video_projects SET language = 'en' WHERE language IS NULL"))
            conn.commit()
    except Exception as mig_err:
        logger.warning(f"Non-fatal schema check notice: {mig_err}")
    
    # Seed default creator channel and trends
    db = SessionLocal()
    try:
        default_channel = db.query(Channel).first()
        if not default_channel:
            default_channel = Channel(
                name="Apex AI Creator Lab",
                platform="YouTube",
                niche="Science & Technology",
                description="High-velocity AI breakthroughs, system design, and creator engineering.",
                target_audience="Engineers, creators, and autonomous system builders",
                tone="Cinematic, authoritative, energetic",
                content_pillars=["AI Engineering", "System Architecture", "Creator Workflows"],
                preferred_styles=["Cinematic", "3D Motion", "Photorealistic"]
            )
            db.add(default_channel)
            db.commit()
            logger.info("Created default channel: Apex AI Creator Lab")

        # Remove legacy mock trends with proper ORM cascade
        mock_trends = db.query(Trend).filter(Trend.is_mock == True).all()
        for t in mock_trends:
            db.delete(t)
        db.commit()
        
        # Ingest live real-time trends if empty
        if db.query(Trend).count() == 0:
            await trend_service.sync_live_youtube_trends(db)

        # Sync built-in Markdown prompt catalog
        from app.services.prompt_registry import prompt_registry
        prompt_registry.sync_defaults(db)
    finally:
        db.close()

    from app.services.pipeline_service import pipeline_service
    pipeline_service.start_scheduler()

    yield
    pipeline_service.shutdown_scheduler()
    logger.info("Shutting down Creator Studio services...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount media storage for streaming & preview
app.mount("/storage", StaticFiles(directory=str(STORAGE_DIR)), name="storage")

# Include API Router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Real-time WebSocket Endpoint
@app.websocket("/ws/jobs/{channel_key}")
async def websocket_jobs(websocket: WebSocket, channel_key: str):
    await ws_manager.connect(websocket, channel_key)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo or process client ping
            await websocket.send_json({"type": "PONG", "received": data})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, channel_key)

@app.get("/health")
def health_check():
    return {
        "status": "HEALTHY",
        "service": settings.PROJECT_NAME,
        "database": "SQLite WAL Active"
    }
