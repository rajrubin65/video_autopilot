from fastapi import APIRouter
from app.api.v1.endpoints import (
    trends,
    scripts,
    video_lab,
    channels,
    providers,
    prompts,
    scheduler,
    publishing,
    analytics,
    assets,
    ideas,
    pipelines,
)

api_router = APIRouter()
api_router.include_router(trends.router, prefix="/trends", tags=["trends"])
api_router.include_router(scripts.router, prefix="/scripts", tags=["scripts"])
api_router.include_router(video_lab.router, prefix="/video-lab", tags=["video-lab"])
api_router.include_router(channels.router, prefix="/channels", tags=["channels"])
api_router.include_router(providers.router, prefix="/providers", tags=["providers"])
api_router.include_router(prompts.router, prefix="/prompts", tags=["prompts"])
api_router.include_router(scheduler.router, prefix="/scheduler", tags=["scheduler"])
api_router.include_router(publishing.router, prefix="/publishing", tags=["publishing"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(assets.router, prefix="/assets", tags=["assets"])
api_router.include_router(ideas.router, prefix="/ideas", tags=["ideas"])
api_router.include_router(pipelines.router, prefix="/pipelines", tags=["pipelines"])
