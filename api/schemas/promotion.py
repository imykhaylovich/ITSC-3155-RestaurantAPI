from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class PromotionBase(BaseModel):
    promotion_code: str
    expiration_date: datetime
    discount_type: str            # e.g. "percent" or "fixed"
    discount_value: Decimal

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}


class PromotionCreate(PromotionBase):
    """
    Used when creating a promotion.
    """
    pass


class PromotionUpdate(BaseModel):
    """
    Used when updating a promotion. All fields optional.
    """
    expiration_date: Optional[datetime] = None
    discount_type: Optional[str] = None
    discount_value: Optional[Decimal] = None

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}


class Promotion(PromotionBase):
    """
    Used when returning a promotion from the API.
    """
    # if you ever add extra fields (like created_at) to the model,
    # you can expose them here as well.
    class ConfigDict:
        from_attributes = True
        json_encoders = {Decimal: lambda v: str(v)}