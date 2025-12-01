from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from sqlalchemy.exc import SQLAlchemyError

from ..models import menu as model
from ..schemas import menu as schema
from typing import List

def create(db: Session, request: schema.MenuItemCreate):
    """
    Create a new menu item in the database.
    """
    try:
        new_item = model.Menu(**request.model_dump())
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        return new_item
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)

def get_menu_by_category(db: Session, category: schema.MenuCategory) -> List[schema.MenuItem]:
    """
    Retrieve all menu items for a given category.
    """
    try:
        items = db.query(model.Menu).filter(model.Menu.category == category).all()
        return items
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    
def search_by_name(db: Session, name: str):
    item = db.query(model.Menu).filter(model.Menu.name.ilike(f"%{name}%")).all()
    if not item:
        raise HTTPException(f"No menu items found matching '{name}'")
    return item

def read_all(db: Session):
    """
    Retrieve all menu items from the database.
    """
    try:
        return db.query(model.Menu).all()
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def read_one(db: Session, item_id: int):
    """
    Retrieve a single menu item by its ID.
    """
    try:
        item = db.query(model.Menu).filter(model.Menu.menu_id == item_id).first()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu item not found!")
        return item
    except SQLAlchemyError as e:
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def update(db: Session, item_id: int, request: schema.MenuItemUpdate):
    """
    Update an existing menu item in the database.
    """
    try:
        item_query = db.query(model.Menu).filter(model.Menu.menu_id == item_id)
        item = item_query.first()

        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu item not found!")

        # Use exclude_unset=True to only update fields that are actually provided
        update_data = request.model_dump(exclude_unset=True)
        item_query.update(update_data, synchronize_session=False)
        db.commit()
        db.refresh(item)
        return item
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)


def delete(db: Session, item_id: int):
    """
    Delete a menu item from the database.
    """
    try:
        item_query = db.query(model.Menu).filter(model.Menu.menu_id == item_id)
        item = item_query.first()

        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu item not found!")

        item_query.delete(synchronize_session=False)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get('orig', e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)