from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.models import Report
from app.database import get_db

router = APIRouter()

@router.get("/reports")
async def get_user_reports(
    user_clerk_id: str,
    db: Session = Depends(get_db)
):
    """Get all reports for a specific user"""
    reports = db.query(Report).filter(
        Report.user_clerk_id == user_clerk_id
    ).order_by(Report.created_at.desc()).all()
    
    return reports