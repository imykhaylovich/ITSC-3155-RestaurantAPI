# api/models/customers.py
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from ..dependencies.database import Base  # keep same import style you use elsewhere

class Customer(Base):
    __tablename__ = "customers"

    # ERD uses customer_id (PK)
    customer_id = Column(Integer, primary_key=True, index=True)

    name    = Column(String(100), nullable=False)
    phone   = Column(String(20),  nullable=True)
    address = Column(String(255), nullable=True)
    email   = Column(String(255), nullable=False, unique=True, index=True)

    # relationships (strings avoid circular imports)
    orders  = relationship("Order", back_populates="customer", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="customer", cascade="all, delete-orphan")