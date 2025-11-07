from pydantic import BaseModel, EmailStr
from typing import Optional


# Defines the common fields and types.
class CustomerBase(BaseModel):
    name: str
    email: EmailStr

    # Optional fields
    phone: Optional[str] = None
    address: Optional[str] = None

    class ConfigDict:
        pass


# Used for POST requests.
class CustomerCreate(CustomerBase):
    pass


# Used for GET, PUT, DELETE requests.
class Customer(CustomerBase):
    customer_id: int #PK in the customer table

    class ConfigDict:
        from_attributes = True