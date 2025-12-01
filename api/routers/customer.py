# api/routers/customers.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..dependencies.database import get_db
from ..controllers import customer as customer_controller
from ..schemas.customer import Customer, CustomerCreate

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/", response_model=list[Customer])
def get_all_customers(db: Session = Depends(get_db)):
    return customer_controller.get_all_customers(db)


@router.get("/{customer_id}", response_model=Customer)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    return customer_controller.get_customer_by_id(db, customer_id)


@router.post("/", response_model=Customer)
def create_customer(request: CustomerCreate, db: Session = Depends(get_db)):
    return customer_controller.create_customer(db, request)


@router.put("/{customer_id}", response_model=Customer)
def update_customer(customer_id: int, request: Customer, db: Session = Depends(get_db)):
    return customer_controller.update_customer(db, customer_id, request)


@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    return customer_controller.delete_customer(db, customer_id)
