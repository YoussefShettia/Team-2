from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict


class PromoCodeBase(BaseModel):
    code: str
    discount_amount: Decimal
    expires_at: Optional[datetime] = None
    is_active: bool = True


class PromoCodeCreate(PromoCodeBase):
    pass


class PromoCodeUpdate(BaseModel):
    code: Optional[str] = None
    discount_amount: Optional[Decimal] = None
    expires_at: Optional[datetime] = None
    is_active: Optional[bool] = None


class PromoCode(PromoCodeBase):
    model_config = ConfigDict(from_attributes=True)
    id: int