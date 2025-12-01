from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from ..controllers import payment as controller
from ..schemas import payment as schema
from ..dependencies.database import get_db

router = APIRouter(
    tags=['Payments'],
    prefix="/payments"
)

@router.post("/", response_model=schema.Payment, status_code=status.HTTP_201_CREATED)
def create_payment(request: schema.PaymentCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)

@router.get("/", response_model=List[schema.Payment])
def read_all_payments(db: Session = Depends(get_db)):
    return controller.read_all(db)

@router.get("/{payment_id}", response_model=schema.Payment)
def read_one_payment(payment_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, payment_id=payment_id)

@router.put("/{payment_id}", response_model=schema.Payment)
def update_payment(payment_id: int, request: schema.PaymentCreate, db: Session = Depends(get_db)):
    return controller.update(db=db, payment_id=payment_id, request=request)

@router.delete("/{payment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_payment(payment_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, payment_id=payment_id)