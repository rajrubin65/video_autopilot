from datetime import datetime
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import PipelineRun, PlatformConnection, VideoPipeline, VideoProject
from app.services.pipeline_service import pipeline_service
from app.services.platform_publisher import platform_publisher

router = APIRouter()


class PublishTargetConfig(BaseModel):
    platform: str  # YouTube, Instagram
    connection_id: Optional[str] = None
    privacy_status: str = "private"


class PipelineCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    channel_id: Optional[str] = None
    is_enabled: bool = True
    schedule_type: str = "MANUAL"  # MANUAL, INTERVAL, CRON
    cron_expression: Optional[str] = None
    interval_minutes: Optional[int] = None
    data_criteria: Dict[str, Any] = {}
    script_config: Dict[str, Any] = {}
    approval_mode: str = "HIL"  # HIL, AUTO_APPROVE
    publish_targets: List[PublishTargetConfig] = []


class PipelineUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_enabled: Optional[bool] = None
    schedule_type: Optional[str] = None
    cron_expression: Optional[str] = None
    interval_minutes: Optional[int] = None
    data_criteria: Optional[Dict[str, Any]] = None
    script_config: Optional[Dict[str, Any]] = None
    approval_mode: Optional[str] = None
    publish_targets: Optional[List[PublishTargetConfig]] = None


class ApproveRunRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    hashtags: Optional[List[str]] = None


class RejectRunRequest(BaseModel):
    reason: Optional[str] = None


class PlatformConnectionCreate(BaseModel):
    platform: str  # YouTube, Instagram
    account_name: str
    credentials_json: Dict[str, Any]


class PlatformConnectionTest(BaseModel):
    platform: str
    credentials_json: Dict[str, Any]


def _serialize_run(run: PipelineRun, db: Session) -> Dict[str, Any]:
    video_url = None
    thumb_url = None
    duration = 0.0
    if run.video_project_id:
        proj = db.query(VideoProject).filter(VideoProject.id == run.video_project_id).first()
        if proj:
            video_url = proj.rendered_video_url
            thumb_url = proj.thumbnail_url
            duration = proj.total_duration_seconds or 0.0

    pipeline = db.query(VideoPipeline).filter(VideoPipeline.id == run.pipeline_id).first()
    return {
        "id": run.id,
        "pipeline_id": run.pipeline_id,
        "pipeline_name": pipeline.name if pipeline else "Pipeline",
        "trigger_type": run.trigger_type,
        "status": run.status,
        "fetched_items": run.fetched_items or [],
        "topic_summary": run.topic_summary,
        "script_id": run.script_id,
        "video_project_id": run.video_project_id,
        "rendered_video_url": video_url,
        "thumbnail_url": thumb_url,
        "duration_seconds": duration,
        "generated_title": run.generated_title,
        "generated_description": run.generated_description,
        "generated_hashtags": run.generated_hashtags or [],
        "publish_results": run.publish_results or [],
        "logs": run.logs or [],
        "error_message": run.error_message,
        "started_at": run.started_at,
        "completed_at": run.completed_at,
        "created_at": run.created_at,
    }


def _serialize_pipeline(p: VideoPipeline, db: Session) -> Dict[str, Any]:
    latest_run = (
        db.query(PipelineRun)
        .filter(PipelineRun.pipeline_id == p.id)
        .order_by(PipelineRun.created_at.desc())
        .first()
    )
    return {
        "id": p.id,
        "name": p.name,
        "description": p.description,
        "channel_id": p.channel_id,
        "is_enabled": p.is_enabled,
        "schedule_type": p.schedule_type,
        "cron_expression": p.cron_expression,
        "interval_minutes": p.interval_minutes,
        "last_run_at": p.last_run_at,
        "next_run_at": p.next_run_at,
        "data_criteria": p.data_criteria or {},
        "script_config": p.script_config or {},
        "approval_mode": p.approval_mode,
        "publish_targets": p.publish_targets or [],
        "latest_run_status": latest_run.status if latest_run else None,
        "created_at": p.created_at,
    }


@router.get("")
def list_pipelines(db: Session = Depends(get_db)):
    pipelines = db.query(VideoPipeline).order_by(VideoPipeline.created_at.desc()).all()
    return [_serialize_pipeline(p, db) for p in pipelines]


@router.post("")
def create_pipeline(req: PipelineCreateRequest, db: Session = Depends(get_db)):
    pipeline = VideoPipeline(
        name=req.name,
        description=req.description,
        channel_id=req.channel_id,
        is_enabled=req.is_enabled,
        schedule_type=req.schedule_type,
        cron_expression=req.cron_expression,
        interval_minutes=req.interval_minutes,
        data_criteria=req.data_criteria,
        script_config=req.script_config,
        approval_mode=req.approval_mode,
        publish_targets=[t.model_dump() for t in req.publish_targets],
    )
    db.add(pipeline)
    db.flush()
    pipeline_service.sync_pipeline_schedule(pipeline)
    db.commit()
    db.refresh(pipeline)
    return _serialize_pipeline(pipeline, db)


@router.patch("/{pipeline_id}")
def update_pipeline(pipeline_id: str, req: PipelineUpdateRequest, db: Session = Depends(get_db)):
    pipeline = db.query(VideoPipeline).filter(VideoPipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")

    for field in (
        "name",
        "description",
        "is_enabled",
        "schedule_type",
        "cron_expression",
        "interval_minutes",
        "data_criteria",
        "script_config",
        "approval_mode",
    ):
        val = getattr(req, field)
        if val is not None:
            setattr(pipeline, field, val)
    if req.publish_targets is not None:
        pipeline.publish_targets = [t.model_dump() for t in req.publish_targets]

    pipeline_service.sync_pipeline_schedule(pipeline)
    db.commit()
    db.refresh(pipeline)
    return _serialize_pipeline(pipeline, db)


@router.delete("/{pipeline_id}")
def delete_pipeline(pipeline_id: str, db: Session = Depends(get_db)):
    pipeline = db.query(VideoPipeline).filter(VideoPipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    pipeline_service.remove_pipeline_schedule(pipeline_id)
    db.delete(pipeline)
    db.commit()
    return {"deleted": True, "id": pipeline_id}


@router.post("/{pipeline_id}/run")
async def run_pipeline_now(pipeline_id: str, db: Session = Depends(get_db)):
    pipeline = db.query(VideoPipeline).filter(VideoPipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")

    run = pipeline_service.create_run_record(pipeline_id, "MANUAL", db)
    pipeline_service.start_pipeline_in_background(pipeline_id, "MANUAL", run.id)
    return _serialize_run(run, db)


@router.get("/runs/all")
def list_all_runs(pipeline_id: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(PipelineRun)
    if pipeline_id:
        query = query.filter(PipelineRun.pipeline_id == pipeline_id)
    runs = query.order_by(PipelineRun.created_at.desc()).limit(50).all()
    return [_serialize_run(r, db) for r in runs]


@router.post("/runs/{run_id}/approve")
async def approve_run(run_id: str, req: ApproveRunRequest, db: Session = Depends(get_db)):
    try:
        run = await pipeline_service.approve_and_publish_run(
            run_id=run_id,
            db=db,
            title=req.title,
            description=req.description,
            hashtags=req.hashtags,
        )
        return _serialize_run(run, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/runs/{run_id}/reject")
def reject_run(run_id: str, req: RejectRunRequest, db: Session = Depends(get_db)):
    try:
        run = pipeline_service.reject_run(run_id, db, reason=req.reason)
        return _serialize_run(run, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/connections/list")
def list_connections(db: Session = Depends(get_db)):
    conns = db.query(PlatformConnection).order_by(PlatformConnection.created_at.desc()).all()
    return [
        {
            "id": c.id,
            "platform": c.platform,
            "account_name": c.account_name,
            "is_active": c.is_active,
            "last_verified_at": c.last_verified_at,
            "has_credentials": bool(c.credentials_json),
        }
        for c in conns
    ]


@router.post("/connections/test")
async def test_connection(req: PlatformConnectionTest):
    return await platform_publisher.test_connection(req.platform, req.credentials_json)


@router.post("/connections")
def save_connection(req: PlatformConnectionCreate, db: Session = Depends(get_db)):
    conn = PlatformConnection(
        platform=req.platform,
        account_name=req.account_name,
        credentials_json=req.credentials_json,
        is_active=True,
        last_verified_at=datetime.utcnow(),
    )
    db.add(conn)
    db.commit()
    db.refresh(conn)
    return {
        "id": conn.id,
        "platform": conn.platform,
        "account_name": conn.account_name,
        "is_active": conn.is_active,
        "last_verified_at": conn.last_verified_at,
        "has_credentials": True,
    }


@router.delete("/connections/{connection_id}")
def delete_connection(connection_id: str, db: Session = Depends(get_db)):
    conn = db.query(PlatformConnection).filter(PlatformConnection.id == connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    db.delete(conn)
    db.commit()
    return {"deleted": True, "id": connection_id}
