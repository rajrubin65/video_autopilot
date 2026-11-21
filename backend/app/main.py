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
    finally:
        db.close()

    yield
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
