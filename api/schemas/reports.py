from datetime import date
from decimal import Decimal
from pydantic import BaseModel


class DailyRevenue(BaseModel):
    date: date
    order_count: int
    total_revenue: Decimal


class DishPopularity(BaseModel):
    menu_item_id: int
    name: str
    times_ordered: int
    review_count: int
    average_rating: float | None = None


class Complaint(BaseModel):
    menu_item_id: int
    dish: str
    rating: int
    comment: str | None = None