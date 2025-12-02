# api/controllers/promotions.py

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status
from fastapi.responses import Response

from ..models.promotions import Promotion as PromotionModel
from ..schemas.promotion import PromotionCreate, PromotionUpdate


def create(db: Session, request: PromotionCreate):
    """
    Create or update a promotion.
    If a promotion with the same promotion_code exists, update its fields.
    Otherwise, create a new promotion.
    """
    try:
        existing_promo = (
            db.query(PromotionModel)
            .filter(PromotionModel.promotion_code == request.promotion_code)
            .first()
        )

        if existing_promo:
            existing_promo.expiration_date = request.expiration_date
            existing_promo.discount_type = request.discount_type
            existing_promo.discount_value = request.discount_value
            promo = existing_promo
        else:
            promo = PromotionModel(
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
        promotions = db.query(PromotionModel).all()
        return promotions
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )


def read_one(db: Session, promotion_code: str):
    try:
        promo = (
            db.query(PromotionModel)
            .filter(PromotionModel.promotion_code == promotion_code)
            .first()
        )
        if not promo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion code not found.",
            )
        return promo
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )


def update(db: Session, promotion_code: str, request: PromotionUpdate):
    try:
        promo = (
            db.query(PromotionModel)
            .filter(PromotionModel.promotion_code == promotion_code)
            .first()
        )

        if not promo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion code not found!",
            )

        # Pydantic v2 uses model_dump; if you're on v1, use request.dict(...)
        update_data = request.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(promo, key, value)

        db.commit()
        db.refresh(promo)
        return promo

    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )


def delete(db: Session, promotion_code: str):
    try:
        promo_query = db.query(PromotionModel).filter(
            PromotionModel.promotion_code == promotion_code
        )
        promo = promo_query.first()

        if not promo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion code not found!",
            )

        promo_query.delete(synchronize_session=False)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )
