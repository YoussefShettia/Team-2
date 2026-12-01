from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from .order_items import OrderItemRead
from .payments import PaymentRead

class OrderBase(BaseModel):
    user_id: int
    order_type: Literal["takeout", "delivery"] = "takeout"
    status: str = Field(default="pending", max_length=50)
    delivery_address: str | None = None
    notes: str | None = None

class OrderCreate(OrderBase): pass
class OrderUpdate(BaseModel):
    order_type: Literal["takeout", "delivery"] | None = None
    status: str | None = Field(default=None, max_length=50)
    delivery_address: str | None = None
    notes: str | None = None

class OrderRead(OrderBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tracking_number: str
    total_amount: Decimal
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemRead] = []
    payment: PaymentRead | None = None


class Order(OrderRead):
    pass