from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import VideoProject, VideoScene
from app.schemas.all import (
    VideoProjectResponse, VideoProjectCreate,
    PromptRefineRequest, PromptRefineResponse, VideoSceneSchema
)
from app.services.video_service import video_service

router = APIRouter()

@router.get("/projects", response_model=List[VideoProjectResponse])
def get_video_projects(channel_id: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(VideoProject)
    if channel_id:
        query = query.filter(VideoProject.channel_id == channel_id)
    return query.order_by(VideoProject.created_at.desc()).all()

@router.get("/projects/{project_id}", response_model=VideoProjectResponse)
def get_project_by_id(project_id: str, db: Session = Depends(get_db)):
    project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found")
    return project

@router.post("/projects", response_model=VideoProjectResponse)
async def create_video_project(req: VideoProjectCreate, db: Session = Depends(get_db)):
    try:
        if req.workflow_type == "SCRIPT_TO_VIDEO" and req.script_id:
            return await video_service.create_project_from_script(req.script_id, db)
        else:
            return await video_service.create_prompt_to_video_project(req, db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create video project: {str(e)}")

@router.post("/projects/from-script/{script_id}", response_model=VideoProjectResponse)
async def create_project_from_script_endpoint(script_id: str, db: Session = Depends(get_db)):
    try:
        return await video_service.create_project_from_script(script_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/refine-prompt", response_model=PromptRefineResponse)
async def refine_prompt_endpoint(req: PromptRefineRequest):
    try:
        return await video_service.refine_prompt(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prompt refinement failed: {str(e)}")

@router.post("/scenes/{scene_id}/generate", response_model=VideoSceneSchema)
async def generate_scene_endpoint(scene_id: str, db: Session = Depends(get_db)):
    try:
        return await video_service.generate_scene_asset(scene_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Scene generation failed: {type(e).__name__}: {str(e)}")

@router.post("/projects/{project_id}/render", response_model=VideoProjectResponse)
async def render_project_endpoint(project_id: str, db: Session = Depends(get_db)):
    try:
        return await video_service.render_final_video(project_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Rendering failed: {type(e).__name__}: {str(e)}")
