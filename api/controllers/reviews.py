from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException
from ..models.reviews import Review
from ..models.menu import Menu
from ..models.customer import Customer
from ..models.orders import Order
from ..schemas.reviews import ReviewCreate

# CREATE
def create_review(db: Session, review_data: ReviewCreate):
    # Validate customer exists
    customer = db.query(Customer).filter(Customer.customer_id == review_data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Validate menu exists
    menu = db.query(Menu).filter(Menu.menu_id == review_data.menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="Menu item not found")

    # Optional: validate order exists
    if review_data.order_id:
        order = db.query(Order).filter(Order.order_id == review_data.order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

    # Create review
    review = Review(**review_data.model_dump())
    db.add(review)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(review)
    return review


# READ ALL
def get_all_reviews(db: Session):
    return db.query(Review).all()


# GET BY REVIEW ID
def get_review_by_id(db: Session, review_id: int):
    review = db.query(Review).filter(Review.review_id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review


# GET BY MENU
def get_reviews_by_menu(db: Session, menu_id: int):
    return db.query(Review).filter(Review.menu_id == menu_id).all()


# GET AVG RATING BY MENU
def get_avg_rating_by_menu(db: Session, menu_id: int):
    avg_rating = db.query(func.avg(Review.rating)).filter(Review.menu_id == menu_id).scalar()
    return float(avg_rating) if avg_rating is not None else None


# GET BY RATING
def get_reviews_by_rating(db: Session, rating: float):
    return db.query(Review).filter(Review.rating == rating).all()


# GET BY CUSTOMER
def get_reviews_by_customer(db: Session, customer_id: int):
    return db.query(Review).filter(Review.customer_id == customer_id).all()


# DELETE
def delete_review(db: Session, review_id: int):
    review = db.query(Review).filter(Review.review_id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    db.delete(review)
    db.commit()
    return review
