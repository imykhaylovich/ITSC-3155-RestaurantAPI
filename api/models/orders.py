from sqlalchemy import Column, ForeignKey, Integer, String, DECIMAL, DATETIME
from sqlalchemy.orm import relationship
from datetime import datetime
from ..dependencies.database import Base


# api/models/orders.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, func
from sqlalchemy.orm import relationship
from ..dependencies.database import Base  # same Base you use elsewhere

class Order(Base):
    __tablename__ = "orders"

    # PK
    order_id = Column(Integer, primary_key=True, index=True)

    # FKs
    customer_id = Column(Integer, ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False)
    promotion_code = Column(String(30), ForeignKey("promotions.promotion_code", ondelete="SET NULL"), nullable=True)

    # Columns (match ERD)
    tracking_number = Column(String(64), unique=True, index=True, nullable=True)
    order_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    status = Column(String(32), nullable=True)

    # Money — use Numeric for DECIMAL(10,2)
    subtotal = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    tax      = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    total_price = Column(Numeric(10, 2), nullable=False, server_default="0.00")

    # Relationships
    customer = relationship("Customer", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")  # order_items table
    payment = relationship("Payment", back_populates="order", uselist=False, cascade="all, delete-orphan")  # 1:1
    promotion = relationship("Promotion", back_populates="orders")