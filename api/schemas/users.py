from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict

Role = Literal["customer", "staff", "chef", "manager"]


class UserBase(BaseModel):
    email: str
    full_name: str
    role: Role = "customer"


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[Role] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None


class User(UserBase):
    # the password is never sent back in a response
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_active: bool
    created_at: datetime