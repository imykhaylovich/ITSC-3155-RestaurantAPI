from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import func
from datetime import datetime
from ..models import orders as order_model
from ..models import payment as model


def create(db: Session, request):
    new_payment = model.Payment(
        order_id=request.order_id,
        card_last4=request.card_last4,
        amount=request.amount,
        transaction_status=request.transaction_status
    )
    try:
        db.add(new_payment)
        db.commit()
        db.refresh(new_payment)
        return new_payment
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    
def get_daily_revenue(db: Session, date: datetime) -> float:
    """
    Calculate total revenue for a specific day based on successful payments.
    
    Args:
        db: Database session
        date: Date to calculate revenue (datetime object)
        
    Returns:
        Total revenue as float
    """
    total = (
        db.query(func.coalesce(func.sum(model.Payment.amount), 0))
        # 🔑 The crucial fix: Add .join() to link Payment and Order tables
        .join(order_model.Order) 
        .filter(func.date(model.Payment.created_at) == date.date())
        .filter(order_model.Order.status == "completed")  # Filter by completed orders
        .scalar()
    )
    # The amount from the Payment table is used for the sum, but we filter
    # based on the status in the joined Order table.
    return float(total)

def read_all(db: Session):
    try:
        return db.query(model.Payment).all()
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def read_one(db: Session, payment_id: int):
    try:
        payment = db.query(model.Payment).filter(model.Payment.payment_id == payment_id).first()
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
        return payment
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def update(db: Session, payment_id: int, request):
    try:
        payment_query = db.query(model.Payment).filter(model.Payment.payment_id == payment_id)
        payment = payment_query.first()
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")

        update_data = request.model_dump(exclude_unset=True)
        payment_query.update(update_data, synchronize_session=False)
        db.commit()
        db.refresh(payment)
        return payment
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def delete(db: Session, payment_id: int):
    try:
        payment_query = db.query(model.Payment).filter(model.Payment.payment_id == payment_id)
        payment = payment_query.first()
        if not payment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")

        payment_query.delete(synchronize_session=False)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)