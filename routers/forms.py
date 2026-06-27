from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas, auth
from typing import List

router = APIRouter(prefix="/forms", tags=["Forms"])

# ─── ADMIN: Create Form ──────────────────────────────────────
@router.post("/", response_model=schemas.FormOut)
def create_form(
    form_data: schemas.FormCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    # Convert pydantic field objects to plain dicts for JSON storage
    fields_as_dicts = [field.dict() for field in form_data.fields]

    new_form = models.Form(
        title=form_data.title,
        description=form_data.description,
        fields=fields_as_dicts,
        created_by=current_user.id
    )
    db.add(new_form)
    db.commit()
    db.refresh(new_form)
    return new_form

# ─── ALL USERS: View All Forms ───────────────────────────────
@router.get("/", response_model=List[schemas.FormOut])
def get_all_forms(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    return db.query(models.Form).all()

# ─── ALL USERS: View Single Form ─────────────────────────────
@router.get("/{form_id}", response_model=schemas.FormOut)
def get_form(
    form_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    form = db.query(models.Form).filter(models.Form.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    return form

# ─── ADMIN: Update Form ──────────────────────────────────────
@router.put("/{form_id}", response_model=schemas.FormOut)
def update_form(
    form_id: int,
    form_data: schemas.FormUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    form = db.query(models.Form).filter(models.Form.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    if form_data.title is not None:
        form.title = form_data.title
    if form_data.description is not None:
        form.description = form_data.description
    if form_data.fields is not None:
        form.fields = [field.dict() for field in form_data.fields]

    db.commit()
    db.refresh(form)
    return form

# ─── ADMIN: Delete Form ──────────────────────────────────────
@router.delete("/{form_id}")
def delete_form(
    form_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    form = db.query(models.Form).filter(models.Form.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    db.delete(form)
    db.commit()
    return {"message": f"Form {form_id} deleted successfully"}