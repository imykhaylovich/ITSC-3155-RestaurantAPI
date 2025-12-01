from pydantic import BaseModel, condecimal, constr
from datetime import datetime
from typing import Optional
from decimal import Decimal


# Defines the common fields.
class ReviewBase(BaseModel):
    customer_id: int
    menu_id: int
    order_id: Optional[int] = None
    rating: condecimal(max_digits=3, decimal_places=1, ge=Decimal('0.0'), le=Decimal('5.0'))
    text: Optional[constr(max_length=1000)] = None

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}
        arbitrary_types_allowed = True

# Used for POST requests.
class ReviewCreate(ReviewBase):
    pass


# Used for GET requests.
class Review(ReviewBase):
    review_id: int
    created_at: datetime

    class ConfigDict:
        from_attributes = True