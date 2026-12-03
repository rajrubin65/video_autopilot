from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import VideoProject, VideoScene
from app.schemas.all import (
    VideoProjectResponse, VideoProjectCreate,
    PromptRefineRequest, PromptRefineResponse, VideoSceneSchema
)
from app.services.video_service import video_service
from app.services.media.opuscar_styles import opuscar_styles
from app.services.ai_gateway.router import ai_router

router = APIRouter()

class VideoProjectSettingsUpdate(BaseModel):
    style_preset: Optional[str] = None
    language: Optional[str] = None
    voice_id: Optional[str] = None
    aspect_ratio: Optional[str] = None

@router.get("/styles")
def get_video_styles():
    """Returns all 99 Lemo-Opuscar video styles with categories, descriptions, and use cases."""
    return opuscar_styles.list_styles()

@router.get("/voices")
def get_video_voices():
    """Returns available Edge-TTS neural voices including English and Malayalam."""
    return ai_router.edge_tts_adapter.voice_catalog

@router.patch("/projects/{project_id}", response_model=VideoProjectResponse)
def update_project_settings(project_id: str, payload: VideoProjectSettingsUpdate, db: Session = Depends(get_db)):
    project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found")
    if payload.style_preset is not None:
        project.style_preset = payload.style_preset
    if payload.language is not None:
        project.language = payload.language
    if payload.voice_id is not None:
        project.voice_id = payload.voice_id
    if payload.aspect_ratio is not None:
        project.aspect_ratio = payload.aspect_ratio
    db.commit()
    db.refresh(project)
    return project

@router.delete("/projects/{project_id}")
def delete_video_project(project_id: str, db: Session = Depends(get_db)):
    """Deletes a video project, its scenes, and cleans up rendered media files on disk."""
    from pathlib import Path
    from app.core.config import MEDIA_DIR, EXPORTS_DIR

    project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found")

    # Collect local files to clean up safely
    files_to_remove = []
    for url in [project.rendered_video_url, project.thumbnail_url]:
        if url and "/storage/exports/" in url:
            files_to_remove.append(EXPORTS_DIR / url.split("/storage/exports/")[-1])
    for sc in project.scenes:
        for url in [sc.generated_video_url, sc.reference_image_url, sc.audio_url]:
            if url and "/storage/media/" in url:
                files_to_remove.append(MEDIA_DIR / url.split("/storage/media/")[-1])

    from app.models.entities import BackgroundJob, PipelineRun, PublishingJob
    db.query(PublishingJob).filter(PublishingJob.video_project_id == project_id).delete(synchronize_session=False)
    db.query(BackgroundJob).filter(BackgroundJob.video_project_id == project_id).update({BackgroundJob.video_project_id: None}, synchronize_session=False)
    db.query(PipelineRun).filter(PipelineRun.video_project_id == project_id).update({PipelineRun.video_project_id: None}, synchronize_session=False)

    db.delete(project)
    db.commit()

    for fpath in files_to_remove:
        try:
            if fpath.exists() and fpath.is_file():
                fpath.unlink()
        except Exception:
            pass

    return {"status": "deleted", "deleted_id": project_id}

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
async def create_project_from_script_endpoint(
    script_id: str,
    style_preset: Optional[str] = None,
    voice_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    try:
        return await video_service.create_project_from_script(
            script_id, db, style_preset=style_preset, voice_id=voice_id
        )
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
async def render_project_endpoint(project_id: str, force_rebuild: bool = True, db: Session = Depends(get_db)):
    try:
        return await video_service.render_final_video(project_id, db, force_rebuild=force_rebuild)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Rendering failed: {type(e).__name__}: {str(e)}")
