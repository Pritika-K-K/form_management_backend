from pydantic import BaseModel, EmailStr
from typing import List, Optional, Any, Dict
from enum import Enum

class RoleEnum(str, Enum):
    admin = "admin"
    user = "user"

# ─── USER SCHEMAS ───────────────────────────────────────────

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: RoleEnum = RoleEnum.user

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: RoleEnum

    class Config:
        from_attributes = True

# ─── FORM FIELD SCHEMA ──────────────────────────────────────

class FieldTypeEnum(str, Enum):
    text = "text"
    number = "number"
    email = "email"

class FormField(BaseModel):
    field_name: str
    field_type: FieldTypeEnum
    required: bool = False

# ─── FORM SCHEMAS ───────────────────────────────────────────

class FormCreate(BaseModel):
    title: str
    description: Optional[str] = None
    fields: List[FormField]

class FormUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    fields: Optional[List[FormField]] = None

class FormOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    fields: List[Dict[str, Any]]
    created_by: int

    class Config:
        from_attributes = True

# ─── RESPONSE SCHEMAS ───────────────────────────────────────

class ResponseCreate(BaseModel):
    form_id: int
    answers: Dict[str, Any]   # {"field_name": "value"}

class ResponseOut(BaseModel):
    id: int
    form_id: int
    user_id: int
    answers: Dict[str, Any]

    class Config:
        from_attributes = True