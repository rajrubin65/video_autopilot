from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import AutomationSchedule, AutomationRule, NotificationRecord

router = APIRouter()

@router.get("/schedules")
def get_schedules(db: Session = Depends(get_db)):
    schedules = db.query(AutomationSchedule).all()
    if not schedules:
        s1 = AutomationSchedule(
            name="Daily YouTube AI Trend Scanner",
            schedule_type="TREND_RESEARCH",
            cron_expression="0 08:00",
            interval_minutes=1440,
            is_enabled=True,
            last_run_at=datetime.utcnow(),
            next_run_at=datetime.utcnow()
        )
        s2 = AutomationSchedule(
            name="Weekly Tech Viral Digest",
            schedule_type="SCRIPT_GEN",
            cron_expression="0 10:00 (Mon)",
            interval_minutes=10080,
            is_enabled=True
        )
        db.add_all([s1, s2])
        db.commit()
        schedules = [s1, s2]
    return schedules

@router.get("/rules")
def get_automation_rules(db: Session = Depends(get_db)):
    rules = db.query(AutomationRule).all()
    if not rules:
        r1 = AutomationRule(
            name="High Velocity Tech Alert",
            trigger_event="TREND_SCORE_THRESHOLD",
            condition_json={"min_score": 88.0, "category": "Science & Technology"},
            action_json={"action": "NOTIFY_CREATOR", "channel": "dashboard"},
            is_enabled=True
        )
        r2 = AutomationRule(
            name="Auto-Scripting for Viral Outliers",
            trigger_event="VIRAL_OUTLIER",
            condition_json={"min_velocity": 100000},
            action_json={"action": "CREATE_DRAFT_SCRIPT"},
            is_enabled=True
        )
        db.add_all([r1, r2])
        db.commit()
        rules = [r1, r2]
    return rules

@router.get("/notifications")
def get_notifications(db: Session = Depends(get_db)):
    records = db.query(NotificationRecord).order_by(NotificationRecord.created_at.desc()).limit(20).all()
    if not records:
        n1 = NotificationRecord(
            title="Trend Velocity Alert: Autonomous AI Studio",
            message="Trend 'I Built an Autonomous AI Software Studio' hit score 94.2. Ready for script generation.",
            notification_type="SUCCESS",
            is_read=False
        )
        n2 = NotificationRecord(
            title="Automated Research Completed",
            message="Scanned 42 trending YouTube tech videos across US and GB regions.",
            notification_type="INFO",
            is_read=True
        )
        db.add_all([n1, n2])
        db.commit()
        records = [n1, n2]
    return records
