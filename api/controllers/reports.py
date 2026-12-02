from datetime import date, datetime, time, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from ..models import orders as order_model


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