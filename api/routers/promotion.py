

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from ..dependencies.database import get_db
from ..controllers import promotions as promo_ctrl
from ..schemas.promotion import Promotion, PromotionCreate, PromotionUpdate

router = APIRouter(
    prefix="/api/v1/promotions",
    tags=["Promotions"],
)


@router.post(
    "/",
    response_model=Promotion,
    status_code=status.HTTP_201_CREATED,
)
def create_promotion(
    request: PromotionCreate,
    db: Session = Depends(get_db),
):
    return promo_ctrl.create(db, request)


@router.get(
    "/",
    response_model=list[Promotion],
)
def read_promotions(
    db: Session = Depends(get_db),
):
    return promo_ctrl.read_all(db)


@router.get(
    "/{promotion_code}",
    response_model=Promotion,
)
def read_promotion(
    promotion_code: str,
    db: Session = Depends(get_db),
):
    return promo_ctrl.read_one(db, promotion_code)


@router.put(
    "/{promotion_code}",
    response_model=Promotion,
)
def update_promotion(
    promotion_code: str,
    request: PromotionUpdate,
    db: Session = Depends(get_db),
):
    return promo_ctrl.update(db, promotion_code, request)


@router.delete(
    "/{promotion_code}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_promotion(
    promotion_code: str,
    db: Session = Depends(get_db),
):
    return promo_ctrl.delete(db, promotion_code)