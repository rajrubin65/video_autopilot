from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import Trend, TrendSource
from app.schemas.all import TrendResponse, TrendAnalysisSchema, TrendImportRequest
from app.services.trend_service import trend_service

router = APIRouter()

@router.get("", response_model=List[TrendResponse])
def get_trends(
    category: Optional[str] = None,
    platform: Optional[str] = None,
    format: Optional[str] = None,
    region: Optional[str] = None,
    date_preset: Optional[str] = None,  # "24h", "7d", "30d", "all"
    sort_by: str = Query("trend_score", pattern="^(trend_score|view_count|velocity_score|published_at)$"),
    db: Session = Depends(get_db)
):
    query = db.query(Trend)

    if category and category != "All":
        query = query.filter(Trend.category == category)
    if platform and platform != "All":
        query = query.filter(Trend.platform == platform)
    if format and format != "All":
        query = query.filter(Trend.format == format)
    if region and region != "All":
        query = query.filter(Trend.region == region)

    now = datetime.utcnow()
    if date_preset == "24h":
        query = query.filter(Trend.published_at >= now - timedelta(hours=24))
    elif date_preset == "7d":
        query = query.filter(Trend.published_at >= now - timedelta(days=7))
    elif date_preset == "30d":
        query = query.filter(Trend.published_at >= now - timedelta(days=30))

    if sort_by == "trend_score":
        query = query.order_by(Trend.trend_score.desc())
    elif sort_by == "view_count":
        query = query.order_by(Trend.view_count.desc())
    elif sort_by == "velocity_score":
        query = query.order_by(Trend.velocity_score.desc())
    elif sort_by == "published_at":
        query = query.order_by(Trend.published_at.desc())

    trends = query.limit(100).all()
    return trends

@router.get("/{trend_id}", response_model=TrendResponse)
def get_trend_by_id(trend_id: str, db: Session = Depends(get_db)):
    trend = db.query(Trend).filter(Trend.id == trend_id).first()
    if not trend:
        raise HTTPException(status_code=404, detail="Trend not found")
    return trend

@router.post("/{trend_id}/analyze", response_model=TrendAnalysisSchema)
async def analyze_trend_endpoint(trend_id: str, db: Session = Depends(get_db)):
    try:
        analysis = await trend_service.analyze_trend(trend_id, db)
        return analysis
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/import-url", response_model=TrendResponse)
def import_trend_url(req: TrendImportRequest, db: Session = Depends(get_db)):
    # Create manual imported trend
    source = db.query(TrendSource).filter(TrendSource.source_type == "URL_IMPORT").first()
    if not source:
        source = TrendSource(name="Manual URL Import", source_type="URL_IMPORT", is_active=True)
        db.add(source)
        db.flush()

    # Extract or synthesize realistic metadata from imported URL
    trend = Trend(
        source_id=source.id,
        platform=req.platform,
        format="Long-form" if "shorts" not in req.url.lower() and "reel" not in req.url.lower() else "Shorts",
        title=f"Imported Video: {req.url.split('/')[-1][:30]}",
        channel_title="Imported Creator Channel",
        url=req.url,
        thumbnail_url="https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=800&auto=format&fit=crop&q=80",
        duration="10:00",
        duration_seconds=600,
        published_at=datetime.utcnow() - timedelta(days=2),
        view_count=150000,
        like_count=12000,
        comment_count=850,
        engagement_rate=8.5,
        trend_score=78.4,
        velocity_score=3125.0,
        region=req.region or "US",
        category=req.category or "Science & Technology",
        estimated_target_audience="General audience"
    )
    db.add(trend)
    db.commit()
    db.refresh(trend)
    return trend
