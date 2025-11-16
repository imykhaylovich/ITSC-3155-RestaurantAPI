from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey, Numeric, func,
    CheckConstraint
)
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Order(Base):
    __tablename__ = "orders"

    # PK
    order_id = Column(Integer, primary_key=True, index=True)

    # FKs
    customer_id    = Column(Integer, ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False, index=True)
    promotion_code = Column(String(30), ForeignKey("promotions.promotion_code", ondelete="SET NULL"), nullable=True, index=True)

    # Columns
    tracking_number = Column(String(64), unique=True, index=True, nullable=True)
    order_date      = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    status          = Column(String(32), nullable=True)
    subtotal        = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    tax             = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    total_price     = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    order_type      = Column(String(20), nullable=False, server_default="takeout")

    # Relationships
    customer   = relationship("Customer", back_populates="orders")
    order_details = relationship("OrderDetail",back_populates="order",cascade="all, delete-orphan" )
    payment    = relationship("Payment", back_populates="order", uselist=False, cascade="all, delete-orphan")
    promotion  = relationship("Promotion", back_populates="orders")

    __table_args__ = (
        CheckConstraint("subtotal >= 0 AND tax >= 0 AND total_price >= 0", name="ck_order_nonnegative"),
    )