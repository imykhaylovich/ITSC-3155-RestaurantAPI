from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status

from ..models import promotion_model  # adjust import to match your project
from ..schemas.promotion import PromotionCreate  # or wherever your schema lives


def create(db: Session, request: PromotionCreate):
    """
    Create or update a promotion.

    If a promotion with the same promotion_code exists, update its fields.
    Otherwise, create a new promotion.
    """
    try:
        # 1. Check if promotion already exists
        existing_promo = (
            db.query(promotion_model.Promotion)
            .filter(promotion_model.Promotion.promotion_code == request.promotion_code)
            .first()
        )

        if existing_promo:
            # Update existing promotion
            existing_promo.expiration_date = request.expiration_date
            existing_promo.discount_type = request.discount_type
            existing_promo.discount_value = request.discount_value

            db.add(existing_promo)
            promo = existing_promo
        else:
            # Create new promotion
            promo = promotion_model.Promotion(
                promotion_code=request.promotion_code,
                expiration_date=request.expiration_date,
                discount_type=request.discount_type,
                discount_value=request.discount_value,
            )
            db.add(promo)

        db.commit()
        db.refresh(promo)
        return promo

    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )
def read_all(db: Session):
    try:
        promotions = db.query(model.Promotion).all()
        return promotions

    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )


def read_one(db: Session, promotion_code: str):
    try:
        promo = (db.query(model.Promotion).filter(model.Promotion.promotion_code == promotion_code).first()
        )
        if not promo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion code not found."
            )
        return promo
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )


def update(db: Session, promotion_code, request):
    try:
        promo = db.query(model.Promotion).filter(model.Promotion.promotion_code == promotion_code)
        if not promo.first():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Promotion code not found!")
        update_data = request.dict(exclude_unset=True)
        promo.update(update_data, synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e)) 
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    return promo.first()


from fastapi import HTTPException, status
from fastapi.responses import Response
from sqlalchemy.exc import SQLAlchemyError

def delete(db: Session, promotion_code: str):
    try:
        promo = db.query(model.Promotion).filter(
            model.Promotion.promotion_code == promotion_code
        )

        if not promo.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion code not found!"
            )

        promo.delete(synchronize_session=False)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )