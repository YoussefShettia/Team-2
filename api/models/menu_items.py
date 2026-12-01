from sqlalchemy import Boolean, Column, DateTime, Integer, String, DECIMAL, func
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255))
    price = Column(DECIMAL(6, 2), nullable=False)
    calories = Column(Integer)
    category = Column(String(50), index=True)
    is_available = Column(Boolean, nullable=False, default=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    order_items = relationship("OrderItem", back_populates="menu_item")
    reviews = relationship("Review", back_populates="menu_item", cascade="all, delete-orphan")