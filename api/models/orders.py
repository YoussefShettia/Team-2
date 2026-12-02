from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import relationship
from ..dependencies.database import Base

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)  # empty for guest orders
    guest_name = Column(String(100), nullable=True)
    guest_phone = Column(String(20), nullable=True)
    tracking_number = Column(String(20), unique=True, index=True, nullable=False)
    order_type = Column(String(20), nullable=False, default="takeout")  # takeout or delivery
    status = Column(String(50), nullable=False, default="pending", index=True)
    total_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    delivery_address = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    customer = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    order_details = relationship("OrderDetail", back_populates="order", cascade="all, delete-orphan")
    payment = relationship("Payment", back_populates="order", uselist=False, cascade="all, delete-orphan")