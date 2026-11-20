from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import Script
from app.schemas.all import ScriptResponse, ScriptGenerateRequest, ScriptUpdate
from app.services.script_service import script_service

router = APIRouter()

@router.get("", response_model=List[ScriptResponse])
def get_scripts(channel_id: Optional[str] = None, status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Script)
    if channel_id:
        query = query.filter(Script.channel_id == channel_id)
    if status and status != "All":
        query = query.filter(Script.status == status)
    return query.order_by(Script.created_at.desc()).all()

@router.get("/{script_id}", response_model=ScriptResponse)
def get_script_by_id(script_id: str, db: Session = Depends(get_db)):
    script = db.query(Script).filter(Script.id == script_id).first()
    if not script:
        raise HTTPException(status_code=404, detail="Script not found")
    return script

@router.post("/generate", response_model=ScriptResponse)
async def generate_script_endpoint(req: ScriptGenerateRequest, db: Session = Depends(get_db)):
    try:
        script = await script_service.generate_script(req, db)
        return script
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Script generation failed: {str(e)}")

@router.put("/{script_id}", response_model=ScriptResponse)
def update_script_endpoint(script_id: str, update: ScriptUpdate, db: Session = Depends(get_db)):
    try:
        return script_service.update_script(script_id, update, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{script_id}/approve", response_model=ScriptResponse)
def approve_script_endpoint(script_id: str, db: Session = Depends(get_db)):
    try:
        return script_service.approve_script(script_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
