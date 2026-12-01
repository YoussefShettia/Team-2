from sqlalchemy import Boolean, Column, DateTime, Integer, Numeric, String
from ..dependencies.database import Base


class PromoCode(Base):
    __tablename__ = "promo_codes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    discount_amount = Column(Numeric(10, 2), nullable=False, default=0.00)
    expires_at = Column(DateTime(timezone=True))
    is_active = Column(Boolean, nullable=False, default=True, index=True)
