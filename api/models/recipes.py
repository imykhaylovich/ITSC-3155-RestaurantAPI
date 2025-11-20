from sqlalchemy import Column, Integer, ForeignKey, Numeric, String
from sqlalchemy.orm import relationship
from api.dependencies.database import Base


class Recipe(Base):
    __tablename__ = "recipe"

    menu_id = Column(Integer, ForeignKey("menu.menu_id", ondelete="CASCADE"), primary_key=True)
    resource_id = Column(Integer, ForeignKey("resources.resource_id", ondelete="CASCADE"), primary_key=True)

    amount = Column(Numeric(10, 2), nullable=False)
    unit   = Column(String(20), nullable=False)

    menu     = relationship("Menu", back_populates="recipes")
    resource = relationship("Resource", back_populates="recipe_items")