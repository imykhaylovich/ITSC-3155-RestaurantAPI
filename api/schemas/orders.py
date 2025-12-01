from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, constr, condecimal, Field
from .order_details import OrderDetail, OrderDetailCreate
from .payment import Payment
from .promotions import PromotionBase
from .customer import Customer, CustomerCreate

# Credit card info
class PaymentInfo(BaseModel):
    card_number: constr(min_length=16, max_length=16) = Field(
        ..., examples=["4111222233334444"])
    expiration_date: constr(min_length=5, max_length=5) = Field(
        ..., examples=["12/26"])
    cvv: constr(min_length=3, max_length=3) = Field(
        ..., examples=["123"])


# Defines the common non-calculated, non-id fields
class OrderBase(BaseModel):
    customer_id: int
    promotion_code: Optional[constr(max_length=30)] = None
    status: Optional[constr(max_length=32)] = None

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}


# Used for POST /orders
class OrderCreate(BaseModel):
    customer_details: CustomerCreate
    items: List[OrderDetailCreate]
    order_type: str = Field(examples=["delivery"])
    promotion_code: Optional[constr(max_length=30)] = None
    status: Optional[constr(max_length=32)] = "pending"
    payment_info: Optional[PaymentInfo] = Field(default=None, description="Credit card info")

    class ConfigDict:
        json_encoders = {Decimal: lambda v: str(v)}


# Used for updating existing orders
class OrderUpdate(BaseModel):
    status: Optional[constr(max_length=32)] = None
    tracking_number: Optional[constr(max_length=64)] = None


class OrderSummary(OrderBase):
    order_id: int
    tracking_number: Optional[constr(max_length=64)] = None
    order_date: datetime
    total_price: condecimal(max_digits=10, decimal_places=2)

    class ConfigDict:
        from_attributes = True

# Used for GET requests
class Order(OrderBase):
    order_id: int #PK in the orders table
    tracking_number: Optional[constr(max_length=64)] = None
    order_date: datetime
    subtotal: condecimal(max_digits=10, decimal_places=2,ge=Decimal('0.00'))
    tax: condecimal(max_digits=10, decimal_places=2,ge=Decimal('0.00'))
    total_price: condecimal(max_digits=10, decimal_places=2,ge=Decimal('0.00'))

    customer: Customer
    order_details: List[OrderDetail]
    payment: Optional[Payment] = None
    promotion: Optional[PromotionBase] = None

    class ConfigDict:
        from_attributes = True
    
class OrderTrackingStatus(BaseModel):
    tracking_number: str
    status: str
    message: str
    eta_minutes: Optional[str] = None