from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..controllers import reports as controller
from ..schemas import reports as schema
from ..dependencies.database import get_db

router = APIRouter(
    tags=['Reports'],
    prefix="/reports"
)


@router.get("/revenue", response_model=schema.DailyRevenue)
def daily_revenue(day: date, db: Session = Depends(get_db)):
    # e.g. /reports/revenue?day=2026-12-01
    return controller.daily_revenue(db, day=day)


@router.get("/popularity", response_model=list[schema.DishPopularity])
def dish_popularity(db: Session = Depends(get_db)):
    # least popular dishes are listed first
    return controller.dish_popularity(db)


@router.get("/complaints", response_model=list[schema.Complaint])
def complaints(max_rating: int = 2, db: Session = Depends(get_db)):
    # reviews rated max_rating stars or lower
    return controller.complaints(db, max_rating=max_rating)