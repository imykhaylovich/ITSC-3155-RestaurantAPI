from sqlalchemy import Column, Integer, String, ForeignKey, Date, DECIMAL, func, UniqueConstraint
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

    # Columns
    rating = Column(DECIMAL(3, 1), nullable=False)       # e.g. 4.5
    text = Column(String(1000), nullable=True)
    created_at = Column(Date, server_default=func.current_date(), nullable=False)

    # Relationships
    customer = relationship("Customer", back_populates="reviews")
    menu     = relationship("Menu", back_populates="reviews")

    __table_args__ = (
        UniqueConstraint("customer_id", "menu_id", name="uq_review_customer_menu"),
    )