from typing import Optional
from pydantic import BaseModel, conint, condecimal
from decimal import Decimal


# Defines the common fields.
class OrderDetailBase(BaseModel):
    menu_item_id: int
    quantity: conint(ge=1) # Must be greater than or equal to 1.

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}


# Used for POST requests.
class OrderDetailCreate(OrderDetailBase):
    pass


# Used for POST /orderdetails
class OrderDetailCreateStandalone(OrderDetailBase):
    order_id: int


# Used for PUT requests
class OrderDetailUpdate(BaseModel):
    quantity: Optional[conint(ge=1)] = None


# Used for GET requests.
class OrderDetail(OrderDetailBase):
    order_item_id: int
    order_id: int
    unit_price: condecimal(max_digits=10, decimal_places=2)
    line_total: condecimal(max_digits=10, decimal_places=2)

    class ConfigDict:
        from_attributes = True