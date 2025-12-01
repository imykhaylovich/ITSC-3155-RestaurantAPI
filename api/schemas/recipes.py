from pydantic import BaseModel, condecimal, constr
from decimal import Decimal
from typing import Optional


# Defines the common fields.
class RecipeBase(BaseModel):
    menu_id: int
    resource_id: int
    amount: condecimal(max_digits=10, decimal_places=2)
    unit: constr(max_length=20)

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}
        from_attributes = True


# Used for POST requests.
class RecipeCreate(RecipeBase):
    pass

class RecipeUpdate(BaseModel):
    menu_id: Optional[int] = None
    resource_id: Optional[int] = None
    amount: Optional[condecimal(max_digits=10, decimal_places=2)] = None
    unit: Optional[constr(max_length=20)] = None

class Recipe(RecipeBase):
    recipe_id: int
    amount: Decimal
    pass

    class ConfigDict:
        from_attributes = True