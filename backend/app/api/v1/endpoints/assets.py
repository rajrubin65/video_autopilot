from typing import List, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import Character, VoiceProfile, GeneratedAsset

router = APIRouter()

class CharacterCreate(BaseModel):
    name: str
    description: str
    visual_style: str = "Cinematic"
    clothing: Optional[str] = None
    avatar_image_url: Optional[str] = None

@router.get("/characters")
def get_characters(db: Session = Depends(get_db)):
    return db.query(Character).all()

@router.post("/characters")
def create_character(req: CharacterCreate, db: Session = Depends(get_db)):
    char = Character(
        name=req.name,
        description=req.description,
        visual_style=req.visual_style,
        clothing=req.clothing,
        avatar_image_url=req.avatar_image_url
    )
    db.add(char)
    db.commit()
    db.refresh(char)
    return char

@router.get("/voices")
def get_voices(db: Session = Depends(get_db)):
    return db.query(VoiceProfile).all()
