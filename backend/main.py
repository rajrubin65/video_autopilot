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
    
    reload = os.environ.get("RELOAD", "0").lower() in ("true", "1")
    
    print("=" * 65)
    print("🎬 Creator Studio AI - Backend Starting")
    print(f"📡 API Gateway: http://{host}:{port}")
    print(f"📚 Interactive Swagger UI: http://{host}:{port}/docs")
    print(f"📁 Media Storage: http://{host}:{port}/storage")
    print(f"🔄 Auto-Reload: {'ENABLED' if reload else 'DISABLED (Production Stable)'}")
    print("=" * 65)
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload,
        reload_dirs=[str(backend_dir / "app")] if reload else None,
        reload_excludes=["*.mp4", "*.jpg", "*.wav", "*.mp3", "*.db*", "*.html", "*.js", "static/*", "templates/*", "storage/*", ".git/*"] if reload else None,
        app_dir=str(backend_dir)
    )
