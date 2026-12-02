from datetime import date
from decimal import Decimal
from pydantic import BaseModel


class DailyRevenue(BaseModel):
    date: date
    order_count: int
    total_revenue: Decimal