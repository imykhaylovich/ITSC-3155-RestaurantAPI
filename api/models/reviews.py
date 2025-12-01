from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, DECIMAL, func, UniqueConstraint
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Review(Base):
    __tablename__ = "reviews"

    # PK
    review_id = Column(Integer, primary_key=True, index=True)

    # FKs
    customer_id = Column(
        Integer,
        ForeignKey("customers.customer_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    menu_id = Column(
        Integer,
        ForeignKey("menu.menu_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    order_id = Column(
        Integer,
        ForeignKey("orders.order_id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    # Columns
    rating = Column(DECIMAL(3, 1), nullable=False)  # e.g., 4.5
    text = Column(String(1000), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    # Relationships
    customer = relationship("Customer", back_populates="reviews")
    menu     = relationship("Menu", back_populates="reviews")
    order    = relationship("Order", backref="reviews")  # optional, no change to Order model

    __table_args__ = (
        UniqueConstraint("customer_id", "menu_id", name="uq_review_customer_menu"),
    )
