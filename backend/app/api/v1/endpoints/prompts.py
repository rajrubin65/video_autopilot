from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import PromptProfile

router = APIRouter()

@router.get("")
def get_prompts(category: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(PromptProfile)
    if category and category != "All":
        query = query.filter(PromptProfile.category == category)
    prompts = query.all()
    if not prompts:
        # Seed default templates
        p1 = PromptProfile(
            name="Cinematic Three-Act YouTube Script",
            category="script_gen",
            template="Create a viral, high-retention script for {title}. Target duration: {duration}. Style: Three-act narrative with dramatic cold-open hook.",
            variables=["title", "duration"],
            is_default=True
        )
        p2 = PromptProfile(
            name="Viral Hook & Curiosity Gap Analyzer",
            category="trend_analysis",
            template="Analyze the video {title}. Identify the primary emotional triggers and breaking points in the first 15 seconds.",
            variables=["title"],
            is_default=True
        )
        p3 = PromptProfile(
            name="Photorealistic Visual Scene Refiner",
            category="prompt_refinement",
            template="Refine visual prompt '{prompt}' into 8K Unreal Engine 5 volumetric lighting cinematic master shot.",
            variables=["prompt"],
            is_default=True
        )
        db.add_all([p1, p2, p3])
        db.commit()
        prompts = [p1, p2, p3]
    return prompts
