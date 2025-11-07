from sqlalchemy import Column, Integer, String, ForeignKey, Date, DECIMAL, func
from sqlalchemy.orm import relationship
from ..dependencies.database import Base

class Review(Base):
    __tablename__ = "reviews"

    # Primary Key
    review_id = Column(Integer, primary_key=True, index=True)

    # Foreign Keys
    customer_id = Column(Integer, ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False)
    menu_id = Column(Integer, ForeignKey("menu.menu_id", ondelete="CASCADE"), nullable=False)

    # Columns
    rating = Column(DECIMAL(3, 1), nullable=False)  # e.g. 4.5
    text = Column(String(1000))
    created_at = Column(Date, server_default=func.current_date())
    # Relationships
    customer = relationship("Customer", back_populates="reviews")
    reviews = relationship("Review", back_populates="menu", cascade="all, delete-orphan")
    __table_args__ = (
        UniqueConstraint("customer_id", "menu_id", name="uq_review_customer_menu"),
    )