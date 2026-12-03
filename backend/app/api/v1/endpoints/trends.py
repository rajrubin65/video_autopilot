from typing import List, Optional
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import Trend, TrendSource
from app.schemas.all import TrendResponse, TrendAnalysisSchema, TrendImportRequest
from app.services.trend_service import trend_service

router = APIRouter()

@router.get("", response_model=List[TrendResponse])
async def get_trends(
    category: Optional[str] = None,
    platform: Optional[str] = None,
    format: Optional[str] = None,
    region: Optional[str] = None,
    search: Optional[str] = None,
    date_preset: Optional[str] = None,  # "24h", "7d", "30d", "all"
    sort_by: str = Query("trend_score", pattern="^(trend_score|view_count|velocity_score|published_at)$"),
    db: Session = Depends(get_db)
):
    def _clean(val: Optional[str]) -> Optional[str]:
        if not val:
            return None
        v = val.strip()
        return None if v.lower() in ("undefined", "null", "none", "") else v

    category = _clean(category)
    platform = _clean(platform)
    format = _clean(format)
    region = _clean(region)
    date_preset = _clean(date_preset)
    search_term = _clean(search)

    query = db.query(Trend).filter(Trend.is_mock == False)

    # If search keyword/hashtag is provided, auto-fetch and sync if not already in DB
    if search_term:
        existing_matches = query.filter(
            (Trend.title.ilike(f"%{search_term}%")) |
            (Trend.category.ilike(f"%{search_term}%")) |
            (Trend.channel_title.ilike(f"%{search_term}%"))
        ).count()
        if existing_matches == 0:
            await trend_service.sync_live_youtube_trends(
                db,
                query=search_term,
                region=region if (region and region != "All") else "US",
                format_type=format if (format and format != "All") else None,
                category=category if (category and category != "All") else None,
                limit=15
            )
            query = db.query(Trend).filter(Trend.is_mock == False)

    # Initial live sync if DB is completely empty
    if query.count() == 0:
        await trend_service.sync_live_youtube_trends(
            db,
            query=search_term,
            region=region if (region and region != "All") else "US",
            format_type=format if (format and format != "All") else None,
            category=category if (category and category != "All") else None
        )
        query = db.query(Trend).filter(Trend.is_mock == False)

    # Apply platform & format filters
    from sqlalchemy import or_

    def _build_search_filter(term: str):
        words = [w for w in term.split() if len(w) >= 3]
        if not words:
            return (Trend.title.ilike(f"%{term}%")) | (Trend.category.ilike(f"%{term}%")) | (Trend.channel_title.ilike(f"%{term}%"))
        clauses = [Trend.title.ilike(f"%{term}%"), Trend.category.ilike(f"%{term}%"), Trend.channel_title.ilike(f"%{term}%")]
        for w in words[:5]:
            clauses.append(Trend.title.ilike(f"%{w}%"))
        return or_(*clauses)

    def _apply_filters(q):
        if search_term:
            q = q.filter(_build_search_filter(search_term))
        if category and category != "All":
            q = q.filter(Trend.category == category)
        if platform and platform != "All":
            q = q.filter(Trend.platform == platform)
        if format and format != "All":
            q = q.filter(Trend.format == format)
        if region and region != "All":
            q = q.filter(Trend.region == region)
        return q

    filtered_query = _apply_filters(query)

    # If the requested filter has 0 results, trigger an on-demand live sync for this exact slice!
    if filtered_query.count() == 0:
        await trend_service.sync_live_youtube_trends(
            db,
            query=search_term,
            region=region if (region and region != "All") else "US",
            format_type=format if (format and format != "All") else None,
            category=category if (category and category != "All") else None,
            limit=15
        )
        filtered_query = _apply_filters(db.query(Trend).filter(Trend.is_mock == False))

    query = filtered_query

    now = datetime.now(timezone.utc)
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

    return query.limit(100).all()

@router.post("/sync-live", response_model=List[TrendResponse])
async def sync_live_trends(
    query: Optional[str] = None,
    region: Optional[str] = None,
    format: Optional[str] = None,
    category: Optional[str] = None,
    limit: int = 15,
    db: Session = Depends(get_db)
):
    """
    Fetches the newest real-time trending videos directly from YouTube with full filter targeting.
    """
    return await trend_service.sync_live_youtube_trends(
        db,
        query=query,
        region=region if (region and region != "All") else "US",
        format_type=format if (format and format != "All") else None,
        category=category if (category and category != "All") else None,
        limit=limit
    )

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
async def import_trend_url(req: TrendImportRequest, db: Session = Depends(get_db)):
    """
    Extracts real-time live data from any YouTube URL and persists it.
    """
    try:
        meta = await trend_service.extract_real_video_metadata_fast(req.url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not extract live metadata from URL: {str(e)}")

    source = db.query(TrendSource).filter(TrendSource.source_type == "URL_IMPORT").first()
    if not source:
        source = TrendSource(name="Manual Live URL Import", source_type="URL_IMPORT", is_active=True)
        db.add(source)
        db.flush()

    pub_date = meta["published_at"]
    trend_score = trend_service.calculate_trend_score(meta["view_count"], meta["like_count"], meta["comment_count"], pub_date)
    
    now = datetime.now(timezone.utc)
    hours_elapsed = max(0.5, (now - pub_date).total_seconds() / 3600.0)
    velocity = round(meta["view_count"] / hours_elapsed, 1)
    engagement_rate = round(((meta["like_count"] + meta["comment_count"]) / max(1, meta["view_count"])) * 100, 2)

    # Check if already imported (by URL or YouTube external_id) and refresh its metrics
    existing = db.query(Trend).filter(
        (Trend.url == meta["url"]) | (Trend.external_id == meta["external_id"])
    ).first()
    if existing:
        existing.title = meta["title"]
        existing.channel_title = meta["channel_title"]
        existing.thumbnail_url = meta["thumbnail_url"]
        existing.duration = meta["duration"]
        existing.duration_seconds = meta["duration_seconds"]
        existing.format = meta["format"]
        existing.view_count = meta["view_count"]
        existing.like_count = meta["like_count"]
        existing.comment_count = meta["comment_count"]
        existing.engagement_rate = engagement_rate
        existing.trend_score = trend_score
        existing.velocity_score = velocity
        existing.language = meta.get("language") or existing.language or "en"
        existing.is_mock = False
        db.commit()
        db.refresh(existing)
        return existing

    trend = Trend(
        source_id=source.id,
        external_id=meta["external_id"],
        platform="YouTube",
        format=meta["format"],
        title=meta["title"],
        channel_title=meta["channel_title"],
        channel_external_id=meta["channel_external_id"],
        url=meta["url"],
        thumbnail_url=meta["thumbnail_url"],
        duration=meta["duration"],
        duration_seconds=meta["duration_seconds"],
        published_at=pub_date,
        view_count=meta["view_count"],
        like_count=meta["like_count"],
        comment_count=meta["comment_count"],
        engagement_rate=engagement_rate,
        trend_score=trend_score,
        velocity_score=velocity,
        region=req.region or "US",
        category=meta.get("category") or req.category or "Science & Technology",
        language=meta.get("language") or "en",
        estimated_target_audience="General viewers",
        is_mock=False
    )
    db.add(trend)
    db.commit()
    db.refresh(trend)
    return trend
