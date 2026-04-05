from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.dashboard_service import get_summary, get_category_breakdown, get_monthly_trend, get_recent_activity
from app.core.dependencies import get_current_user

router = APIRouter()

# All logged-in users can see the dashboard
@router.get("/summary")
def summary(db: Session = Depends(get_db), _ = Depends(get_current_user)):
    return get_summary(db)

@router.get("/by-category")
def by_category(db: Session = Depends(get_db), _ = Depends(get_current_user)):
    return get_category_breakdown(db)

@router.get("/monthly-trend")
def monthly_trend(db: Session = Depends(get_db), _ = Depends(get_current_user)):
    return get_monthly_trend(db)

@router.get("/recent")
def recent(db: Session = Depends(get_db), _ = Depends(get_current_user)):
    return get_recent_activity(db)