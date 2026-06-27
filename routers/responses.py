from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas, auth
from typing import List

router = APIRouter(prefix="/responses", tags=["Responses"])

# ─── USER: Submit a Form Response ────────────────────────────
@router.post("/", response_model=schemas.ResponseOut)
def submit_response(
    response_data: schemas.ResponseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Verify form exists
    form = db.query(models.Form).filter(models.Form.id == response_data.form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    # Validate required fields are answered
    for field in form.fields:
        if field.get("required") and field["field_name"] not in response_data.answers:
            raise HTTPException(
                status_code=400,
                detail=f"Required field missing: {field['field_name']}"
            )

    new_response = models.FormResponse(
        form_id=response_data.form_id,
        user_id=current_user.id,
        answers=response_data.answers
    )
    db.add(new_response)
    db.commit()
    db.refresh(new_response)
    return new_response

# ─── ADMIN: View All Responses for a Form ────────────────────
@router.get("/form/{form_id}", response_model=List[schemas.ResponseOut])
def get_responses_for_form(
    form_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    form = db.query(models.Form).filter(models.Form.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    return db.query(models.FormResponse).filter(models.FormResponse.form_id == form_id).all()

# ─── USER: View my own responses ─────────────────────────────
@router.get("/my", response_model=List[schemas.ResponseOut])
def get_my_responses(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    return db.query(models.FormResponse).filter(models.FormResponse.user_id == current_user.id).all()