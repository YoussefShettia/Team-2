from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ReviewBase(BaseModel):
    menu_item_id: int
    user_id: int
    rating: int = Field(ge=1, le=5)     # 1 to 5 stars
    comment: Optional[str] = None


class ReviewCreate(ReviewBase):
    pass


class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    comment: Optional[str] = None


class Review(ReviewBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime