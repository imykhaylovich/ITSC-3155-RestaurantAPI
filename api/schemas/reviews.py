from pydantic import BaseModel, condecimal, constr
from typing import Optional
from datetime import date
from decimal import Decimal


# Defines the common fields.
class ReviewBase(BaseModel):
    customer_id: int
    menu_id: int
    rating: condecimal(max_digits=3, decimal_places=1, ge=Decimal('0.0'), le=Decimal('5.0'))
    text: Optional[constr(max_length=1000)] = None

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}


# Used for POST requests.
class ReviewCreate(ReviewBase):
    pass


# Used for GET requests.
class Review(ReviewBase):
    review_id: int
    created_at: date

    class ConfigDict:
        from_attributes = True