from pydantic import BaseModel, constr, condecimal
from typing import Optional
from decimal import Decimal


# Defines the common fields.
class MenuItemBase(BaseModel):
    name: constr(max_length=100)
    price: condecimal(max_digits=10, decimal_places=2, ge=Decimal('0.00'))
    category: constr(max_length=100)

    # Optional fields
    calories: Optional[str] = None

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}


# Used for POST requests.
class MenuItemCreate(MenuItemBase):
    pass


# Used for PUT requests.
class MenuItemUpdate(MenuItemBase):
    name: Optional[constr(max_length=100)] = None
    price: Optional[condecimal(max_digits=10, decimal_places=2, ge=Decimal('0.00'))] = None
    category: Optional[constr(max_length=100)] = None
    calories: Optional[str] = None


# Used for GET requests.
class MenuItem(MenuItemBase):
    menu_id: int #PK in the menu table

    class ConfigDict:
        from_attributes = True