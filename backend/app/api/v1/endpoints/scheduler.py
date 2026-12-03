from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.entities import AutomationSchedule, AutomationRule, NotificationRecord

router = APIRouter()

@router.get("/schedules")
def get_schedules(db: Session = Depends(get_db)):
    return db.query(AutomationSchedule).all()

@router.post("/schedules")
def create_schedule(name: str, cron_expression: str, db: Session = Depends(get_db)):
    sc = AutomationSchedule(name=name, cron_expression=cron_expression, is_enabled=True)
    db.add(sc)
    db.commit()
    db.refresh(sc)
    return sc

@router.get("/rules")
def get_automation_rules(db: Session = Depends(get_db)):
    return db.query(AutomationRule).all()

@router.post("/rules")
def create_rule(name: str, trigger_event: str, db: Session = Depends(get_db)):
    rule = AutomationRule(
        name=name,
        trigger_event=trigger_event,
        condition_json={"min_score": 85.0},
        action_json={"action": "NOTIFY_CREATOR"},
        is_enabled=True
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule

@router.get("/notifications")
def get_notifications(db: Session = Depends(get_db)):
    return db.query(NotificationRecord).order_by(NotificationRecord.created_at.desc()).limit(25).all()


@router.post("/notifications/{notification_id}/read")
def mark_notification_read(notification_id: str, db: Session = Depends(get_db)):
    rec = db.query(NotificationRecord).filter(NotificationRecord.id == notification_id).first()
    if rec:
        rec.is_read = True
        db.commit()
    return {"ok": True, "id": notification_id}


@router.post("/notifications/read-all")
def mark_all_notifications_read(db: Session = Depends(get_db)):
    db.query(NotificationRecord).filter(NotificationRecord.is_read == False).update({"is_read": True}, synchronize_session=False)
    db.commit()
    return {"ok": True}
