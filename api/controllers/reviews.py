from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status
from fastapi.responses import Response

from ..models import reviews as reviews_model
from ..schemas.reviews import ReviewCreate


def create(db: Session, request: ReviewCreate):
    """
    Create a new review.

    A review is uniquely identified by (customer_id, menu_id),
    so we prevent duplicates for the same customer + menu item.
    """
    try:
        # Check if this customer already left a review for this menu item
        existing_review = (
            db.query(reviews_model.Review)
            .filter(
                reviews_model.Review.customer_id == request.customer_id,
                reviews_model.Review.menu_id == request.menu_id,
            )
            .first()
        )

        if existing_review:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Review for this menu item by this customer already exists.",
            )

        # Create the review
        review = reviews_model.Review(
            customer_id=request.customer_id,
            menu_id=request.menu_id,
            rating=request.rating,
            text=request.text,
        )

        db.add(review)
        db.commit()
        db.refresh(review)
        return review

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
    """
    Return all reviews.
    """
    try:
        reviews = db.query(reviews_model.Review).all()
        return reviews
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )


def read_menu(db: Session, menu_id: int):
    """
    Return all reviews for a given menu item.
    """
    try:
        review_list = (
            db.query(reviews_model.Review)
            .filter(reviews_model.Review.menu_id == menu_id)
            .all()
        )

        if not review_list:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No reviews found for this menu item.",
            )

        return review_list
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )