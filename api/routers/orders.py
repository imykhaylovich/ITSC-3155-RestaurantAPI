from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from ..controllers import orders as controller
from ..schemas import orders as schema
from ..dependencies.database import get_db

router = APIRouter(
    tags=['Orders'],
    prefix="/orders"
)

@router.post("/", response_model=schema.Order, status_code=status.HTTP_201_CREATED)
def create_order(request: schema.OrderCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)

@router.get("/", response_model=List[schema.OrderSummary])
def read_all_orders(db: Session = Depends(get_db)):
    return controller.read_all(db)

@router.get("/{order_id}", response_model=schema.Order)
def read_one_order(order_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, order_id=order_id)

@router.get("/track/{tracking_number}", response_model=schema.OrderTrackingStatus)
def track_order(tracking_number: str, db: Session = Depends(get_db)):
    return controller.read_by_tracking_number(db=db, tracking_number=tracking_number)

@router.put("/{order_id}", response_model=schema.Order)
def update_order(order_id: int, request: schema.OrderUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, order_id=order_id)

@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(order_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, order_id=order_id)