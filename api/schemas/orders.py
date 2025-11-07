from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, constr, condecimal


# Defines the common non-calculated, non-id fields
class OrderBase(BaseModel):
    customer_id: int

    # Optional fields
    promotion_code: Optional[constr(max_length=30)] = None
    status: Optional[constr(max_length=32)] = None

    class Config:
        json_encoders = {Decimal: lambda v: str(v)}


# Used for POST /orders
class OrderCreate(OrderBase):
    items: List["OrderDetailCreate"]
    pass


# Used for updating existing orders
class OrderUpdate(BaseModel):
    status: Optional[constr(max_length=32)] = None
    tracking_number: Optional[constr(max_length=64)] = None


# Used for GET requests
class Order(OrderBase):
    order_id: int #PK in the orders table
    tracking_number: Optional[constr(max_length=64)] = None
    order_date: datetime
    subtotal: condecimal(max_digits=10, decimal_places=2,ge=Decimal('0.00'))
    tax: condecimal(max_digits=10, decimal_places=2,ge=Decimal('0.00'))
    total_price: condecimal(max_digits=10, decimal_places=2,ge=Decimal('0.00'))

    customer: "CustomerSimple"
    order_details: List["OrderDetail"]
    payment: Optional["Payment"] = None
    promotion: Optional["Promotion"] = None

    class ConfigDict:
        from_attributes = True