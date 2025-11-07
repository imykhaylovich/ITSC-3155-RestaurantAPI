from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey, Numeric,
    UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class OrderDetail(Base):
    __tablename__ = "order_details" 

    # PK
    order_item_id = Column(Integer, primary_key=True, index=True)

    # FKs
    order_id     = Column(Integer, ForeignKey("orders.order_id", ondelete="CASCADE"), nullable=False, index=True)
    menu_item_id = Column(Integer, ForeignKey("menu.menu_id",   ondelete="CASCADE"), nullable=False, index=True)

    # Fields
    quantity   = Column(Integer, nullable=False, server_default="1")      # was 'quanity' and String(3)
    unit_price = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    line_total = Column(Numeric(10, 2), nullable=False, server_default="0.00")  # was 'Numer'

    # Relationships
    order = relationship("Order", back_populates="order_details")
    menu  = relationship("Menu",  back_populates="order_details")

    # Constraints
    __table_args__ = (
        UniqueConstraint("order_id", "menu_item_id", name="uq_order_menu_item"),
        CheckConstraint("quantity >= 1", name="ck_quantity_positive"),
    )