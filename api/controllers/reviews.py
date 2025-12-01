from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException, status
from fastapi.responses import Response

from ..models import reviews as reviews_model

from ..schemas.reviews import ReviewCreate
from sqlalchemy import func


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
            order_id=request.order_id,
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
    
def get_review_by_id(db: Session, review_id: int):
    """
    Get review by primary key ID.
    """
    review = db.query(reviews_model.Review).filter(
        reviews_model.Review.review_id == review_id
    ).first()
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")
    return review


def get_avg_rating_by_menu(db: Session, menu_id: int):
    """
    Return average rating for a given menu item.
    """
    avg_rating = db.query(func.avg(reviews_model.Review.rating)).filter(
        reviews_model.Review.menu_id == menu_id
    ).scalar()
    return float(avg_rating) if avg_rating is not None else None


def get_reviews_by_rating(db: Session, rating: float):
    """
    Return all reviews with a specific rating.
    """
    return db.query(reviews_model.Review).filter(
        reviews_model.Review.rating == rating
    ).all()


def get_reviews_by_customer(db: Session, customer_id: int):
    """
    Return all reviews by a specific customer.
    """
    return db.query(reviews_model.Review).filter(
        reviews_model.Review.customer_id == customer_id
    ).all()
