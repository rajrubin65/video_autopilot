from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import Channel
from app.schemas.all import ChannelResponse, ChannelCreate

router = APIRouter()

@router.get("", response_model=List[ChannelResponse])
def get_channels(db: Session = Depends(get_db)):
    return db.query(Channel).order_by(Channel.created_at.desc()).all()

@router.post("", response_model=ChannelResponse)
def create_channel(req: ChannelCreate, db: Session = Depends(get_db)):
    channel = Channel(
        name=req.name,
        platform=req.platform,
        niche=req.niche,
        description=req.description,
        target_audience=req.target_audience,
        language=req.language,
        tone=req.tone,
        branding_guidelines=req.branding_guidelines,
        content_pillars=req.content_pillars,
        preferred_styles=req.preferred_styles
    )
    db.add(channel)
    db.commit()
    db.refresh(channel)
    return channel

@router.get("/{channel_id}", response_model=ChannelResponse)
def get_channel_by_id(channel_id: str, db: Session = Depends(get_db)):
    channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    return channel
