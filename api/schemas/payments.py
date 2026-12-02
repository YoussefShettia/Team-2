from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict

Method = Literal["card", "cash", "wallet"]
PaymentStatus = Literal["pending", "completed", "failed", "refunded"]


class PaymentBase(BaseModel):
    order_id: int
    amount: Decimal
    method: Method
    status: PaymentStatus = "pending"
    transaction_ref: Optional[str] = None


class PaymentCreate(PaymentBase):
    pass


class PaymentUpdate(BaseModel):
    amount: Optional[Decimal] = None
    method: Optional[Method] = None
    status: Optional[PaymentStatus] = None
    transaction_ref: Optional[str] = None


class PaymentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int
    amount: Decimal
    method: str
    status: str
    transaction_ref: str | None = None
    created_at: datetime


class Payment(PaymentRead):
    pass