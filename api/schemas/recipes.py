from pydantic import BaseModel, condecimal, constr
from decimal import Decimal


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