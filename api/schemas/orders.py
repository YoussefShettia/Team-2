from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from .order_items import OrderItemRead
from .payments import PaymentRead

class OrderBase(BaseModel):
    user_id: int | None = None          # leave empty to order as a guest
    guest_name: str | None = Field(default=None, max_length=100)
    guest_phone: str | None = Field(default=None, max_length=20)
    order_type: Literal["takeout", "delivery"] = "takeout"
    status: str = Field(default="pending", max_length=50)
    delivery_address: str | None = None
    notes: str | None = None

class OrderCreate(OrderBase):
    @model_validator(mode="after")
    def check_customer_info(self):
        # either an account (user_id) or a guest name and phone number
        if self.user_id is None and not (self.guest_name and self.guest_phone):
            raise ValueError("Give a user_id, or a guest_name and guest_phone to order without an account")
        if self.order_type == "delivery" and not self.delivery_address:
            raise ValueError("A delivery order needs a delivery_address")
        return self

class OrderUpdate(BaseModel):
    guest_name: str | None = Field(default=None, max_length=100)
    guest_phone: str | None = Field(default=None, max_length=20)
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