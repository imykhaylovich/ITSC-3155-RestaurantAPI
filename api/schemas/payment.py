from pydantic import BaseModel, condecimal, constr
from typing import Optional
from datetime import datetime
from decimal import Decimal


# Defines the common fields.
class PaymentBase(BaseModel):
    order_id: int
    card_last4: constr(pattern=r'^\d{4}$')
    amount: condecimal(max_digits=10, decimal_places=2)
    transaction_status: Optional[constr(max_length=32)] = None

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}


# Used for POST requests
class PaymentCreate(PaymentBase):
    order_id: int
    pass


# Used for GET requests.
class Payment(PaymentBase):
    payment_id: int # PK in the payment table
    created_at: datetime
    transaction_status: str

    class ConfigDict:
        from_attributes = True