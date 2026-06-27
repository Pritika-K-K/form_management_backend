from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, JSON, Text, Enum
from sqlalchemy.orm import relationship
from database import Base
import enum

class RoleEnum(str, enum.Enum):
    admin = "admin"
    user = "user"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(Enum(RoleEnum), default=RoleEnum.user)

    responses = relationship("FormResponse", back_populates="user")


class Form(Base):
    __tablename__ = "forms"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    # fields stored as JSON list:
    # [{"field_name": "Age", "field_type": "number", "required": true}, ...]
    fields = Column(JSON, nullable=False, default=[])
    created_by = Column(Integer, ForeignKey("users.id"))

    creator = relationship("User")
    responses = relationship("FormResponse", back_populates="form")


class FormResponse(Base):
    __tablename__ = "form_responses"

    id = Column(Integer, primary_key=True, index=True)
    form_id = Column(Integer, ForeignKey("forms.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    # answers stored as JSON: {"field_name": "value", ...}
    answers = Column(JSON, nullable=False)

    form = relationship("Form", back_populates="responses")
    user = relationship("User", back_populates="responses")