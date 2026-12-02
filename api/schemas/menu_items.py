from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict


class MenuItemBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: Decimal
    calories: Optional[int] = None
    category: Optional[str] = None      # e.g. vegetarian, spicy, kids, low fat
    is_available: bool = True


class MenuItemCreate(MenuItemBase):
    pass


class MenuItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    calories: Optional[int] = None
    category: Optional[str] = None
    is_available: Optional[bool] = None


class MenuItem(MenuItemBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime