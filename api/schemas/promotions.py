from pydantic import BaseModel, condecimal, constr, validator
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal


# Defines the common fields.
class PromotionBase(BaseModel):
    promotion_code: constr(max_length=30)
    expiration_date: datetime
    discount_type: constr(max_length=20)
    discount_value: condecimal(max_digits=5, decimal_places=2, ge=Decimal('0.00'))

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}
        from_attributes = True

# Used for POST /promotions
class PromotionCreate(PromotionBase):
    pass


# Used for updating existing promotions
class PromotionUpdate(BaseModel):
    expiration_date: Optional[datetime] = None
    discount_type: Optional[constr(max_length=20)] = None
    discount_value: Optional[condecimal(max_digits=5, decimal_places=2, ge=Decimal('0.00'))] = None
    # the promotion code (PK) shouldn't be updated