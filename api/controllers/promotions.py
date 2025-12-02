from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response

from ..database import get_db
from ..models import promotion
from ..schemas.promotion import (
    Promotion,   
    PromotionCreate,
    PromotionUpdate,
)

router = APIRouter(
    prefix="/api/v1/promotions",
    tags=["Promotions"],
)
def _create_or_update(db: Session, request: PromotionCreate):
    """
    Create or update a promotion.
    If a promotion with the same promotion_code exists, update its fields.
    Otherwise, create a new promotion.
    """
    try:
        existing_promo = (
            db.query(promotion.Promotion)
            .filter(promotion.Promotion.promotion_code == request.promotion_code)
            .first()
        )

        if existing_promo:
            existing_promo.expiration_date = request.expiration_date
            existing_promo.discount_type = request.discount_type
            existing_promo.discount_value = request.discount_value
            promo = existing_promo
        else:
            promo = promotion.Promotion(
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


def _read_all(db: Session):
    try:
        promotions = db.query(promotion.Promotion).all()
        return promotions
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )


def _read_one(db: Session, promotion_code: str):
    try:
        promo = (
            db.query(promotion.Promotion)
            .filter(promotion.Promotion.promotion_code == promotion_code)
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


def _update(db: Session, promotion_code: str, request: PromotionUpdate):
    try:
        promo = (
            db.query(promotion.Promotion)
            .filter(promotion.Promotion.promotion_code == promotion_code)
            .first()
        )

        if not promo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion code not found!",
            )

        update_data = request.dict(exclude_unset=True)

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


def _delete(db: Session, promotion_code: str):
    try:
        promo_query = db.query(promotion.Promotion).filter(
            promotion.Promotion.promotion_code == promotion_code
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

# ---------- FASTAPI ROUTES----------

@router.post(
    "/",
    response_model=Promotion,
    status_code=status.HTTP_201_CREATED,
)
def create_promotion(
    request: PromotionCreate,
    db: Session = Depends(get_db),
):
    return _create_or_update(db, request)


@router.get(
    "/",
    response_model=list[Promotion],
)
def read_promotions(
    db: Session = Depends(get_db),
):
    return _read_all(db)


@router.get(
    "/{promotion_code}",
    response_model=Promotion,
)
def read_promotion(
    promotion_code: str,
    db: Session = Depends(get_db),
):
    return _read_one(db, promotion_code)


@router.put(
    "/{promotion_code}",
    response_model=Promotion,
)
def update_promotion(
    promotion_code: str,
    request: PromotionUpdate,
    db: Session = Depends(get_db),
):
    return _update(db, promotion_code, request)


@router.delete(
    "/{promotion_code}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_promotion(
    promotion_code: str,
    db: Session = Depends(get_db),
):
    return _delete(db, promotion_code)
