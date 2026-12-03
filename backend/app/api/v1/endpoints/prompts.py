from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import PromptProfile
from app.services.prompt_registry import prompt_registry

router = APIRouter()


class PromptCreateRequest(BaseModel):
    name: str
    category: str
    description: Optional[str] = None
    template: str
    variables: List[str] = []
    prompt_key: Optional[str] = None


class PromptUpdateRequest(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    template: Optional[str] = None
    variables: Optional[List[str]] = None
    is_active: Optional[bool] = None


def _serialize_prompt(p: PromptProfile) -> dict:
    return {
        "id": p.id,
        "prompt_key": p.prompt_key,
        "name": p.name,
        "category": p.category,
        "description": p.description,
        "template": p.template,
        "default_template": p.default_template,
        "variables": p.variables or [],
        "is_default": p.is_default,
        "is_active": p.is_active if p.is_active is not None else True,
        "is_customized": bool(p.default_template and p.template != p.default_template),
        "version": p.version or 1,
    }


@router.get("")
def get_prompts(category: Optional[str] = None, search: Optional[str] = None, db: Session = Depends(get_db)):
    prompt_registry.sync_defaults(db)
    query = db.query(PromptProfile)
    if category and category != "All":
        query = query.filter(PromptProfile.category == category)
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                PromptProfile.name.ilike(term),
                PromptProfile.prompt_key.ilike(term),
                PromptProfile.category.ilike(term),
                PromptProfile.description.ilike(term),
                PromptProfile.template.ilike(term),
            )
        )
    prompts = query.order_by(PromptProfile.category, PromptProfile.name).all()
    return [_serialize_prompt(p) for p in prompts]


@router.get("/categories")
def get_prompt_categories(db: Session = Depends(get_db)):
    prompt_registry.sync_defaults(db)
    prompts = db.query(PromptProfile).all()
    counts: dict = {}
    for p in prompts:
        counts[p.category] = counts.get(p.category, 0) + 1
    return [{"category": k, "count": v} for k, v in sorted(counts.items())]


@router.post("")
def create_prompt(req: PromptCreateRequest, db: Session = Depends(get_db)):
    key = req.prompt_key or req.name.lower().strip().replace(" ", "_")
    prompt = PromptProfile(
        prompt_key=key,
        name=req.name,
        category=req.category,
        description=req.description,
        template=req.template,
        default_template=req.template,
        variables=req.variables,
        is_default=False,
        is_active=True,
    )
    db.add(prompt)
    db.commit()
    db.refresh(prompt)
    return _serialize_prompt(prompt)


@router.put("/{prompt_id}")
def update_prompt(prompt_id: str, req: PromptUpdateRequest, db: Session = Depends(get_db)):
    prompt = db.query(PromptProfile).filter(PromptProfile.id == prompt_id).first()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")

    if req.name is not None:
        prompt.name = req.name
    if req.category is not None:
        prompt.category = req.category
    if req.description is not None:
        prompt.description = req.description
    if req.template is not None:
        prompt.template = req.template
        prompt.version = (prompt.version or 1) + 1
    if req.variables is not None:
        prompt.variables = req.variables
    if req.is_active is not None:
        prompt.is_active = req.is_active

    db.commit()
    db.refresh(prompt)
    return _serialize_prompt(prompt)


@router.post("/{prompt_id}/reset")
def reset_prompt(prompt_id: str, db: Session = Depends(get_db)):
    prompt = db.query(PromptProfile).filter(PromptProfile.id == prompt_id).first()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    if prompt.default_template:
        prompt.template = prompt.default_template
        prompt.version = (prompt.version or 1) + 1
        db.commit()
        db.refresh(prompt)
    return _serialize_prompt(prompt)


@router.delete("/{prompt_id}")
def delete_prompt(prompt_id: str, db: Session = Depends(get_db)):
    prompt = db.query(PromptProfile).filter(PromptProfile.id == prompt_id).first()
    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    if prompt.is_default:
        raise HTTPException(status_code=400, detail="Built-in default prompts cannot be deleted; use Reset instead.")
    db.delete(prompt)
    db.commit()
    return {"deleted": True, "id": prompt_id}
