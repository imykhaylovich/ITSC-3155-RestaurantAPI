from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from ..schemas.reviews import ReviewCreate, Review as ReviewSchema
from ..dependencies.database import get_db
from ..controllers import reviews as controller

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)

# CREATE
@router.post("/", response_model=ReviewSchema)
def create(review: ReviewCreate, db: Session = Depends(get_db)):
    return controller.create_review(db, review)

# READ ALL
@router.get("/", response_model=List[ReviewSchema])
def read_all(db: Session = Depends(get_db)):
    return controller.get_all_reviews(db)

# GET REVIEW BY ID
@router.get("/{review_id}", response_model=ReviewSchema)
def get_by_id(review_id: int, db: Session = Depends(get_db)):
    return controller.get_review_by_id(db, review_id)

# GET REVIEWS BY MENU
@router.get("/by-menu/{menu_id}", response_model=List[ReviewSchema])
def get_by_menu(menu_id: int, db: Session = Depends(get_db)):
    return controller.get_reviews_by_menu(db, menu_id)

# GET AVG RATING FOR MENU
@router.get("/by-menu/{menu_id}/avg")
def get_avg_rating(menu_id: int, db: Session = Depends(get_db)):
    return {"menu_id": menu_id, "avg_rating": controller.get_avg_rating_by_menu(db, menu_id)}

# GET REVIEWS BY RATING
@router.get("/by-rating/{rating}", response_model=List[ReviewSchema])
def get_by_rating(rating: float, db: Session = Depends(get_db)):
    return controller.get_reviews_by_rating(db, rating)

# GET REVIEWS BY CUSTOMER
@router.get("/by-customer/{customer_id}", response_model=List[ReviewSchema])
def get_by_customer(customer_id: int, db: Session = Depends(get_db)):
    return controller.get_reviews_by_customer(db, customer_id)

# DELETE REVIEW
@router.delete("/{review_id}", response_model=ReviewSchema)
def delete(review_id: int, db: Session = Depends(get_db)):
    return controller.delete_review(db, review_id)
