import os
import sys
from pathlib import Path

# Ensure backend directory is in sys.path
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

# Configure Windows asyncio event loop policy
if sys.platform == "win32":
    import asyncio
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    except Exception:
        pass

import uvicorn

if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 8000))
    
    print("=" * 65)
    print("🎬 Creator Studio AI - Backend Starting")
    print(f"📡 API Gateway: http://{host}:{port}")
    print(f"📚 Interactive Swagger UI: http://{host}:{port}/docs")
    print(f"📁 Media Storage: http://{host}:{port}/storage")
    print("=" * 65)
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True,
        reload_dirs=[str(backend_dir / "app")],
        reload_excludes=["*.mp4", "*.jpg", "*.wav", "*.mp3", "*.db", "*.db-wal", "*.db-shm", "*.log", "storage/*", ".git/*"],
        app_dir=str(backend_dir)
    )
