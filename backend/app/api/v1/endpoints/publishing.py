from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import PublishingJob, VideoProject

router = APIRouter()

@router.get("/jobs")
def get_publishing_jobs(db: Session = Depends(get_db)):
    jobs = db.query(PublishingJob).order_by(PublishingJob.created_at.desc()).all()
    return jobs

@router.post("/request-approval/{project_id}")
def request_publishing(project_id: str, db: Session = Depends(get_db)):
    project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
    if not project:
        return {"error": "Project not found"}
    
    job = PublishingJob(
        channel_id=project.channel_id or "default-channel",
        video_project_id=project.id,
        platform="YouTube",
        status="PENDING_APPROVAL",
        metadata_json={
            "title": project.title,
            "description": f"Created via Creator Studio AI. Rendered duration: {project.total_duration_seconds}s",
            "privacyStatus": "private"
        }
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job
