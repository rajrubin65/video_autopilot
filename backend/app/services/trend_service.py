import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.entities import Trend, TrendSource, TrendMetricSnapshot, TrendAnalysis
from app.services.ai_gateway.router import ai_router

logger = logging.getLogger("creator_studio.trend_service")

class TrendService:
    def calculate_trend_score(self, views: int, likes: int, comments: int, published_at: datetime) -> float:
        """
        Sophisticated velocity & engagement scoring algorithm.
        Score = Velocity Factor * Engagement Multiplier * Recency Decay
        """
        now = datetime.utcnow()
        hours_elapsed = max(0.5, (now - published_at).total_seconds() / 3600.0)
        
        # Velocity: Views per hour
        views_per_hour = views / hours_elapsed
        
        # Engagement rate
        engagement_rate = ((likes + comments * 2) / max(1, views)) if views > 0 else 0.0
        
        # Engagement multiplier: 1.0 to 3.0
        engagement_mult = 1.0 + min(2.0, engagement_rate * 25.0)
        
        # Recency bonus for content under 48 hours
        recency_factor = 1.25 if hours_elapsed < 48 else (1.0 if hours_elapsed < 168 else 0.8)
        
        raw_score = (views_per_hour ** 0.45) * engagement_mult * recency_factor
        # Normalize into 0-100 score
        normalized_score = min(99.8, max(15.0, raw_score / 15.0))
        return round(normalized_score, 1)

    def seed_initial_trends(self, db: Session):
        """Seeds realistic, diverse creator trends if database is empty."""
        if db.query(Trend).count() > 0:
            return

        source = TrendSource(
            name="YouTube Trends Global Discovery",
            source_type="YOUTUBE",
            is_active=True,
            config={"regions": ["US", "GB", "IN", "DE"]}
        )
        db.add(source)
        db.flush()

        sample_trends = [
            {
                "title": "I Built an Autonomous AI Software Studio in 48 Hours",
                "channel_title": "System Architect Daily",
                "platform": "YouTube",
                "format": "Long-form",
                "category": "Science & Technology",
                "region": "US",
                "url": "https://www.youtube.com/watch?v=mock_tech_01",
                "thumbnail_url": "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=800&auto=format&fit=crop&q=80",
                "duration": "14:22",
                "duration_seconds": 862,
                "view_count": 842100,
                "like_count": 68400,
                "comment_count": 5210,
                "hours_ago": 18,
                "target_audience": "Software Engineers & Tech Founders"
            },
            {
                "title": "Why Agents Will Replace 80% of Traditional SaaS Pipelines",
                "channel_title": "AI Nexus Review",
                "platform": "YouTube",
                "format": "Long-form",
                "category": "Science & Technology",
                "region": "US",
                "url": "https://www.youtube.com/watch?v=mock_tech_02",
                "thumbnail_url": "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?w=800&auto=format&fit=crop&q=80",
                "duration": "11:05",
                "duration_seconds": 665,
                "view_count": 412000,
                "like_count": 39500,
                "comment_count": 2840,
                "hours_ago": 36,
                "target_audience": "Developers & AI Enthusiasts"
            },
            {
                "title": "The Secret Formula Behind MrBeast's 3-Second Retention Loop",
                "channel_title": "Creator Psychology Lab",
                "platform": "YouTube",
                "format": "Long-form",
                "category": "Entertainment",
                "region": "US",
                "url": "https://www.youtube.com/watch?v=mock_creator_01",
                "thumbnail_url": "https://images.unsplash.com/photo-1579208575657-c595a05383b7?w=800&auto=format&fit=crop&q=80",
                "duration": "09:45",
                "duration_seconds": 585,
                "view_count": 1250000,
                "like_count": 112000,
                "comment_count": 9150,
                "hours_ago": 12,
                "target_audience": "Content Creators & Video Editors"
            },
            {
                "title": "10 Mind-Blowing AI Tools That Feel Illegal to Know in 2026",
                "channel_title": "Future Tech Pulse",
                "platform": "YouTube",
                "format": "Shorts",
                "category": "Science & Technology",
                "region": "US",
                "url": "https://www.youtube.com/watch?v=mock_short_01",
                "thumbnail_url": "https://images.unsplash.com/photo-1633493106115-09849202ca21?w=800&auto=format&fit=crop&q=80",
                "duration": "00:58",
                "duration_seconds": 58,
                "view_count": 3100000,
                "like_count": 240000,
                "comment_count": 14200,
                "hours_ago": 8,
                "target_audience": "Gen Z Creators & Tech Students"
            },
            {
                "title": "How Quantum Computing Just Solved the Unsolvable Protein Fold",
                "channel_title": "Quantum Frontiers",
                "platform": "YouTube",
                "format": "Long-form",
                "category": "Education",
                "region": "GB",
                "url": "https://www.youtube.com/watch?v=mock_science_01",
                "thumbnail_url": "https://images.unsplash.com/photo-1507668077129-56e32842fceb?w=800&auto=format&fit=crop&q=80",
                "duration": "18:30",
                "duration_seconds": 1110,
                "view_count": 620000,
                "like_count": 51000,
                "comment_count": 4800,
                "hours_ago": 26,
                "target_audience": "Academics, Researchers & Scientists"
            },
            {
                "title": "Zero to 1 Million Subscribers: The Masterclass No One Talks About",
                "channel_title": "Viral Growth Protocol",
                "platform": "YouTube",
                "format": "Long-form",
                "category": "Howto & Style",
                "region": "US",
                "url": "https://www.youtube.com/watch?v=mock_growth_01",
                "thumbnail_url": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=800&auto=format&fit=crop&q=80",
                "duration": "22:15",
                "duration_seconds": 1335,
                "view_count": 980000,
                "like_count": 89000,
                "comment_count": 7300,
                "hours_ago": 40,
                "target_audience": "YouTubers & Media Agencies"
            }
        ]

        now = datetime.utcnow()
        for item in sample_trends:
            pub_date = now - timedelta(hours=item["hours_ago"])
            engagement_rate = (item["like_count"] + item["comment_count"]) / item["view_count"]
            trend_score = self.calculate_trend_score(item["view_count"], item["like_count"], item["comment_count"], pub_date)
            velocity = round(item["view_count"] / max(1, item["hours_ago"]), 1)

            trend = Trend(
                source_id=source.id,
                title=item["title"],
                channel_title=item["channel_title"],
                platform=item["platform"],
                format=item["format"],
                category=item["category"],
                region=item["region"],
                url=item["url"],
                thumbnail_url=item["thumbnail_url"],
                duration=item["duration"],
                duration_seconds=item["duration_seconds"],
                published_at=pub_date,
                view_count=item["view_count"],
                like_count=item["like_count"],
                comment_count=item["comment_count"],
                engagement_rate=round(engagement_rate * 100, 2),
                trend_score=trend_score,
                velocity_score=velocity,
                estimated_target_audience=item["target_audience"],
                is_mock=True
            )
            db.add(trend)
            db.flush()

            # Add metric snapshot
            snapshot = TrendMetricSnapshot(
                trend_id=trend.id,
                view_count=item["view_count"],
                like_count=item["like_count"],
                comment_count=item["comment_count"],
                snapshot_time=now
            )
            db.add(snapshot)

        db.commit()
        logger.info("Seeded initial Creator Studio viral trends successfully.")

    async def analyze_trend(self, trend_id: str, db: Session) -> TrendAnalysis:
        trend = db.query(Trend).filter(Trend.id == trend_id).first()
        if not trend:
            raise ValueError(f"Trend {trend_id} not found")

        # Check if already analyzed
        existing = db.query(TrendAnalysis).filter(TrendAnalysis.trend_id == trend_id).first()
        if existing:
            return existing

        prompt = (
            f"Analyze the viral strategy for this video:\n"
            f"Title: {trend.title}\n"
            f"Channel: {trend.channel_title}\n"
            f"Views: {trend.view_count}\n"
            f"Category: {trend.category}\n"
            f"Format: {trend.format}\n"
            f"Return an in-depth breakdown of the opening hook, content structure, storytelling, and creator recommendations."
        )

        resp = await ai_router.route_llm(prompt, task="trend_analysis")
        data = resp.structured_data or {}

        analysis = TrendAnalysis(
            trend_id=trend.id,
            hook_analysis=data.get("hook_analysis", "High velocity curiosity hook"),
            content_structure=data.get("content_structure", {}),
            storytelling_technique=data.get("storytelling_technique", "Escalating Information Gap"),
            target_audience=data.get("target_audience", trend.estimated_target_audience),
            emotional_triggers=data.get("emotional_triggers", ["Curiosity", "Empowerment"]),
            visual_style=data.get("visual_style", "High contrast kinetic dark studio"),
            narration_style=data.get("narration_style", "Authoritative and engaging"),
            engagement_strategy=data.get("engagement_strategy", "Controversial discussion prompt"),
            creation_potential_score=data.get("creation_potential_score", 9.0),
            actionable_recommendations=data.get("actionable_recommendations", []),
            suggested_video_angles=data.get("suggested_video_angles", []),
            raw_response=data
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        return analysis

trend_service = TrendService()
