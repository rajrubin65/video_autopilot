from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import Character, VoiceProfile, GeneratedAsset

router = APIRouter()

@router.get("/characters")
def get_characters(db: Session = Depends(get_db)):
    chars = db.query(Character).all()
    if not chars:
        c1 = Character(
            name="Alex Thorne",
            description="Senior AI Researcher with sleek cyberpunk glasses and minimalist dark jacket",
            visual_style="Cinematic Photorealistic",
            clothing="Dark obsidian techwear",
            avatar_image_url="https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&auto=format&fit=crop&q=80"
        )
        c2 = Character(
            name="Dr. Maya Lin",
            description="Quantum Systems Architect, charismatic and authoritative narrator",
            visual_style="Cinematic Photorealistic",
            clothing="Minimalist gray laboratory blazer",
            avatar_image_url="https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=400&auto=format&fit=crop&q=80"
        )
        db.add_all([c1, c2])
        db.commit()
        chars = [c1, c2]
    return chars

@router.get("/voices")
def get_voices(db: Session = Depends(get_db)):
    voices = db.query(VoiceProfile).all()
    if not voices:
        v1 = VoiceProfile(
            name="Marcus - Deep Narrative",
            provider="Studio TTS",
            gender="Male",
            accent="American",
            is_default=True
        )
        v2 = VoiceProfile(
            name="Elena - Fast Tech Explainer",
            provider="Studio TTS",
            gender="Female",
            accent="British",
            is_default=False
        )
        db.add_all([v1, v2])
        db.commit()
        voices = [v1, v2]
    return voices
