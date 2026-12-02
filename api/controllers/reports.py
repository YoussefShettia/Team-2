from datetime import date, datetime, time, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from ..models import orders as order_model
from ..models import menu_items as menu_item_model
from ..models import reviews as review_model


def order_total(order):
    """What the customer paid: the saved total (after promo) or the sum of the items."""
    if order.total_amount and order.total_amount > 0:
        return Decimal(order.total_amount)
    return sum((item.unit_price * item.quantity for item in order.items), Decimal("0.00"))


def daily_revenue(db: Session, day: date):
    start = datetime.combine(day, time.min)
    end = start + timedelta(days=1)
    try:
        orders = db.query(order_model.Order).filter(
            order_model.Order.created_at >= start,
            order_model.Order.created_at < end,
        ).all()
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)

    # cancelled orders do not count as sales
    counted = [order for order in orders if order.status != "cancelled"]
    return {
        "date": day,
        "order_count": len(counted),
        "total_revenue": sum((order_total(order) for order in counted), Decimal("0.00")),
    }


def dish_popularity(db: Session):
    """Every dish with how often it was ordered and its rating, least popular first."""
    try:
        dishes = db.query(menu_item_model.MenuItem).all()
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)

    report = []
    for dish in dishes:
        ratings = [review.rating for review in dish.reviews]
        report.append({
            "menu_item_id": dish.id,
            "name": dish.name,
            "times_ordered": sum(item.quantity for item in dish.order_items),
            "review_count": len(ratings),
            "average_rating": round(sum(ratings) / len(ratings), 2) if ratings else None,
        })
    return sorted(report, key=lambda row: row["times_ordered"])


def complaints(db: Session, max_rating: int = 2):
    """Low-rated reviews so staff can see why customers were unhappy."""
    try:
        reviews = db.query(review_model.Review).filter(review_model.Review.rating <= max_rating).all()
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)

    return [
        {
            "menu_item_id": review.menu_item_id,
            "dish": review.menu_item.name,
            "rating": review.rating,
            "comment": review.comment,
        }
        for review in reviews
    ]