from sqlalchemy import (
    Column, Integer, String, DateTime, Numeric, func,
    CheckConstraint
)
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Promotion(Base):
    __tablename__ = "promotions"

    promotion_code = Column(String(30), primary_key=True, index=True)
    expiration_date = Column(DateTime(timezone=True), nullable=False)
    discount_type   = Column(String(20), nullable=False)
    discount_value  = Column(Numeric(5, 2), nullable=False, server_default="0.00")

    orders = relationship("Order", back_populates="promotion")

    __table_args__ = (
        CheckConstraint("discount_value >= 0", name="ck_discount_value_nonnegative"),
    )