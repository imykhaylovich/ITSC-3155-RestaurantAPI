from typing import Optional
from pydantic import BaseModel, conint, condecimal
from decimal import Decimal


# Defines the common fields.
class OrderDetailBase(BaseModel):
    menu_item_id: int
    quantity: conint(ge=1) # Must be greater than or equal to 1.

    class Config:
        json_encoders = {Decimal: lambda v: str(v)}


# Used for POST requests.
class OrderDetailCreate(OrderDetailBase):
    pass


# Used for GET requests.
class OrderDetail(OrderDetailBase):
    order_item_id: int
    order_id: int
    unit_price: condecimal(max_digits=10, decimal_places=2)
    total_price: condecimal(max_digits=10, decimal_places=2)

    class Config:
        from_attributes = True