from pydantic import BaseModel, constr, condecimal
from typing import Optional
from decimal import Decimal
from enum import Enum

class MenuCategory(str, Enum):
    Vegetarian = "Vegetarian"
    Hot_Sandwich = "Hot Sandwich"
    Cold_Sandwich = "Cold Sandwich"
    Spicy = "Spicy"
    Kids = "Kids"
    Low_Fat = "Low Fat"

# Defines the common fields.
class MenuItemBase(BaseModel):
    name: constr(max_length=100)
    price: condecimal(max_digits=10, decimal_places=2, ge=Decimal('0.00'))
    category: MenuCategory 
    calories: Optional[int] = None

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}


# Used for POST requests.
class MenuItemCreate(MenuItemBase):
    pass


# Used for PUT requests.
class MenuItemUpdate(MenuItemBase):
    name: Optional[constr(max_length=100)] = None
    price: Optional[condecimal(max_digits=10, decimal_places=2, ge=Decimal('0.00'))] = None
    category: Optional[MenuCategory] = None
    calories: Optional[int] = None


# Used for GET requests.
class MenuItem(MenuItemBase):
    menu_id: int #PK in the menu table

    class ConfigDict:
        from_attributes = True