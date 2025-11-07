from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Resource(Base):
    __tablename__ = "resources"

    # PK
    resource_id = Column(Integer, primary_key=True, index=True)

    # Columns
    name         = Column(String(100), nullable=False, unique=True)
    default_unit = Column(String(20), nullable=False)

    # Relationships
    recipe_items = relationship("Recipe", back_populates="resource", cascade="all, delete-orphan")