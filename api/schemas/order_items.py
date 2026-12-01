from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class OrderItemBase(BaseModel):
    quantity: int
    unit_price: Decimal = Decimal("0.00")


class OrderItemCreate(OrderItemBase):
    order_id: int
    menu_item_id: int


class OrderItemUpdate(BaseModel):
    order_id: Optional[int] = None
    menu_item_id: Optional[int] = None
    quantity: Optional[int] = None
    unit_price: Optional[Decimal] = None


class OrderItem(OrderItemBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int
    menu_item_id: int


class OrderItemRead(OrderItem):
    pass
