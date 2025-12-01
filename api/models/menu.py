from sqlalchemy import Column, Integer, String, Numeric, Enum
from sqlalchemy.orm import relationship
from ..dependencies.database import Base
import enum

class MenuCategory(str, enum.Enum):
    Vegetarian = "Vegetarian"
    Hot_Sandwich = "Hot Sandwich"
    Cold_Sandwich = "Cold Sandwich"
    Spicy = "Spicy"
    Kids = "Kids"
    Low_Fat = "Low Fat"

class Menu(Base):
    __tablename__ = "menu"

    # PK
    menu_id = Column(Integer, primary_key=True, index=True)

    # Columns
    name      = Column(String(100), nullable=False)
    price     = Column(Numeric(10, 2), nullable=False, server_default="0.00")
    calories  = Column(Integer, nullable=True)
    category  = Column(Enum(MenuCategory, native_enum=False), nullable=False)

    # Relationships
    order_details = relationship("OrderDetail", back_populates="menu", cascade="all, delete-orphan")
    reviews       = relationship("Review", back_populates="menu", cascade="all, delete-orphan")
    recipes = relationship("Recipe", back_populates="menu", cascade="all, delete-orphan")