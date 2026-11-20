from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import ContentIdea, Trend
from app.services.ai_gateway.router import ai_router

router = APIRouter()

class IdeaCreate(BaseModel):
    title: str
    hook: Optional[str] = None
    concept: Optional[str] = None
    target_platform: str = "YouTube"
    format: str = "Long-form"
    trend_id: Optional[str] = None
    tags: List[str] = []

@router.get("")
def get_ideas(db: Session = Depends(get_db)):
    return db.query(ContentIdea).order_by(ContentIdea.created_at.desc()).all()

@router.post("")
def create_idea(req: IdeaCreate, db: Session = Depends(get_db)):
    idea = ContentIdea(
        title=req.title,
        hook=req.hook,
        concept=req.concept,
        target_platform=req.target_platform,
        format=req.format,
        trend_id=req.trend_id,
        tags=req.tags,
        status="SAVED"
    )
    db.add(idea)
    db.commit()
    db.refresh(idea)
    return idea

@router.post("/generate-from-trends")
async def generate_ideas_from_trends(db: Session = Depends(get_db)):
    """
    Derives real original video ideas from the latest live trending videos.
    """
    trends = db.query(Trend).filter(Trend.is_mock == False).order_by(Trend.trend_score.desc()).limit(3).all()
    if not trends:
        raise HTTPException(status_code=400, detail="No live trends found to generate ideas from.")

    new_ideas = []
    for trend in trends:
        prompt = (
            f"Generate an original, viral video concept based on this live trending YouTube video:\n"
            f"Title: {trend.title}\n"
            f"Channel: {trend.channel_title}\n"
            f"Views: {trend.view_count}\n"
            f"Category: {trend.category}\n"
            f"Provide an original title, a high-stakes hook, and 3 keyword tags."
        )
        resp = await ai_router.route_llm(prompt, task="idea_generation")
        data = resp.structured_data or {}
        
        idea_title = data.get("title") or f"Original Perspective on: {trend.title[:45]}"
        idea_hook = data.get("hook") or f"Most people completely misunderstand {trend.title[:30]}. Here is the truth."
        
        idea = ContentIdea(
            trend_id=trend.id,
            title=idea_title,
            hook=idea_hook,
            target_platform="YouTube",
            format=trend.format,
            estimated_virality_score=round(trend.trend_score * 0.95, 1),
            tags=[trend.category, "AI", "Trending"],
            status="SAVED"
        )
        db.add(idea)
        new_ideas.append(idea)

    db.commit()
    return new_ideas
