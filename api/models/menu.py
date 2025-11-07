from sqlalchemy import Column, Integer, String, Numeric
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Menu(Base):
    __tablename__ = "menu"

    # PK
    menu_id = Column(Integer, primary_key=True, index=True)

    # Columns
    name      = Column(String(100), nullable=False)
    price     = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    calories  = Column(String(50), nullable=True)
    category  = Column(String(100), nullable=False, index=True)

    # Relationships
    order_details = relationship("OrderDetail", back_populates="menu", cascade="all, delete-orphan")
    reviews       = relationship("Review", back_populates="menu", cascade="all, delete-orphan")
    recipes = relationship("Recipe", back_populates="menu", cascade="all, delete-orphan")