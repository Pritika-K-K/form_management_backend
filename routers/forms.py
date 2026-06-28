from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas, auth
from typing import List, Optional
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

router = APIRouter(tags=["Forms"])

SECRET_KEY = "your_secret_key_change_this"
ALGORITHM = "HS256"

# Helper — optional auth (for public endpoints)
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="/login/swagger", auto_error=False)

def get_optional_user(
    token: Optional[str] = Depends(oauth2_scheme_optional),
    db: Session = Depends(get_db)
):
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        return db.query(models.User).filter(models.User.id == user_id).first()
    except JWTError:
        return None

def validate_answers(fields: list, answers: dict):
    """Check required fields are present and types match."""
    for field in fields:
        fname = field["name"]
        ftype = field["type"]
        required = field.get("required", False)

        if required and fname not in answers:
            raise HTTPException(status_code=400, detail=f"Missing required field: {fname}")

        if fname in answers:
            value = answers[fname]
            if ftype == "number":
                if not isinstance(value, (int, float)):
                    raise HTTPException(status_code=400, detail=f"Field '{fname}' must be a number")
            elif ftype == "email":
                if not isinstance(value, str) or "@" not in value:
                    raise HTTPException(status_code=400, detail=f"Field '{fname}' must be a valid email")
            elif ftype == "text":
                if not isinstance(value, str):
                    raise HTTPException(status_code=400, detail=f"Field '{fname}' must be text")

# POST /forms — admin only
@router.post("/forms", response_model=schemas.FormOut)
def create_form(
    form_data: schemas.FormCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    if not form_data.fields:
        raise HTTPException(status_code=400, detail="Form must have at least one field")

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

# GET /forms — public (no auth needed)
@router.get("/forms", response_model=List[schemas.FormOut])
def get_all_forms(db: Session = Depends(get_db)):
    return db.query(models.Form).all()

# GET /forms/{id} — public
@router.get("/forms/{form_id}", response_model=schemas.FormOut)
def get_form(form_id: int, db: Session = Depends(get_db)):
    form = db.query(models.Form).filter(models.Form.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    return form

# PUT /forms/{id} — admin only
@router.put("/forms/{form_id}", response_model=schemas.FormOut)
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
        form.fields = [f.dict() for f in form_data.fields]

    db.commit()
    db.refresh(form)
    return form

# DELETE /forms/{id} — admin only
@router.delete("/forms/{form_id}")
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
    return {"message": "deleted"}   # test checks this exact message

# POST /forms/{id}/submit — logged in users
@router.post("/forms/{form_id}/submit")
def submit_form(
    form_id: int,
    answers: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    form = db.query(models.Form).filter(models.Form.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    validate_answers(form.fields, answers)

    new_response = models.FormResponse(
        form_id=form_id,
        user_id=current_user.id,
        answers=answers
    )
    db.add(new_response)
    db.commit()
    db.refresh(new_response)
    return {"message": "submitted", "response_id": new_response.id}

# GET /forms/{id}/responses — admin only
@router.get("/forms/{form_id}/responses")
def get_form_responses(
    form_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin)
):
    form = db.query(models.Form).filter(models.Form.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")

    responses = db.query(models.FormResponse).filter(
        models.FormResponse.form_id == form_id
    ).all()

    result = []
    for r in responses:
        result.append({
            "id": r.id,
            "form_id": r.form_id,
            "user_id": r.user_id,
            "user_email": r.user.email,   # test checks this
            "answers": r.answers
        })
    return result