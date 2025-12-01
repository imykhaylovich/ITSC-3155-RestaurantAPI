from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models.customer import Customer
from ..schemas.customer import CustomerCreate, Customer as CustomerSchema


def get_all_customers(db: Session):
    return db.query(Customer).all()


def get_customer_by_id(db: Session, customer_id: int):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

def create_customer(db: Session, request: CustomerCreate):
    # Check duplicate email
    existing = db.query(Customer).filter(Customer.email == request.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_customer = Customer(
        name=request.name,
        email=request.email,
        phone=request.phone,
        address=request.address,
    )
    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    return new_customer


def update_customer(db: Session, customer_id: int, request: CustomerSchema):
    customer = get_customer_by_id(db, customer_id)

    # Update only provided fields
    update_data = request.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(customer, key, value)

    db.commit()
    db.refresh(customer)
    return customer
