from fastapi import APIRouter, Depends, status, HTTPException
from datetime import datetime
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

@router.get("/date-range", response_model=List[schema.OrderSummary], summary="Get orders by date range")
def read_orders_by_date_range(
    start: str, # start date as MM-DD-YYYY string
    end: str,   # end date as MM-DD-YYYY string
    db: Session = Depends(get_db)
):
    """
    Returns a list of orders created between the start and end dates (inclusive).

    **Date Format:** MM-DD-YYYY
    """
    DATE_FORMAT = "%m-%d-%Y"
    try:
        # 1. Parse and validate the date strings
        parsed_start_date = datetime.strptime(start, DATE_FORMAT)
        # Note: We parse the end date, and set the time to the last moment of the day (23:59:59.999...)
        # to make the filter inclusive of the end date.
        parsed_end_date = datetime.strptime(end, DATE_FORMAT).replace(hour=23, minute=59, second=59, microsecond=999999)

        # 2. Basic validation: Start date must be before or equal to the end date
        if parsed_start_date > parsed_end_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Start date cannot be after the end date."
            )

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Dates must be provided in MM-DD-YYYY format."
        )

    # 3. Call the controller function
    return controller.read_by_date_range(db, parsed_start_date, parsed_end_date)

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