# app/schemas.py
from __future__ import annotations
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict
import enum


# ----- Enums (mirror DB enums) -----
class ReportStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


# ----- User schemas -----
class UserBase(BaseModel):
    clerk_id: str = Field(..., description="Clerk user id")
    email: EmailStr
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    # when creating a user you might not supply clerk_id (depends on flow),
    # but kept required here to match your DB primary key usage.
    clerk_id: str
    email: EmailStr
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class UserRead(UserBase):
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    # all optional for patch-style updates
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ----- Report schemas -----
class ReportBase(BaseModel):
    title: str
    description: Optional[str] = None
    status: Optional[ReportStatus] = ReportStatus.PENDING
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    overall_score: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = None
    evaluation_type: Optional[str] = None
    agent_name: Optional[str] = None
    error_message: Optional[str] = None
    file_url: Optional[str] = None
    file_type: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ReportCreate(ReportBase):
    # id, timestamps, and user_clerk_id are typically set server-side
    user_clerk_id: Optional[str] = None


class ReportRead(ReportBase):
    id: str
    user_clerk_id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    # optional: include nested user summary
    user: Optional[UserRead] = None


class ReportUpdate(BaseModel):
    # all fields optional for partial update
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ReportStatus] = None
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    overall_score: Optional[str] = None
    metrics: Optional[Dict[str, Any]] = None
    evaluation_type: Optional[str] = None
    agent_name: Optional[str] = None
    error_message: Optional[str] = None
    file_url: Optional[str] = None
    file_type: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ----- Convenience list / pagination schemas -----
class ReportList(BaseModel):
    total: int
    items: List[ReportRead]

    model_config = ConfigDict(from_attributes=True)
