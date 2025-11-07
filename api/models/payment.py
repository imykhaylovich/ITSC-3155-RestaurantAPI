from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey, Numeric,
    CheckConstraint, func
)
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Payment(Base):
    __tablename__ = "payments"
    # PK
    payment_id = Column(Integer, primary_key=True, index=True)

    # FK
    order_id = Column(
        Integer,ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False,unique=True,index=True)

    # Columns
    card_last4 = Column(String(4), nullable=False)  
    transaction_status = Column(String(32), nullable=True)
    amount = Column(Numeric(10, 2), nullable=False, server_default="0.00")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationship
    order = relationship("Order", back_populates="payment")

    __table_args__ = (
        CheckConstraint("amount >= 0", name="ck_payment_amount_nonnegative"),
    )