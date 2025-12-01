from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from ..schemas import menu as schema
from ..controllers import menu as controller
from ..dependencies.database import get_db


router = APIRouter(
    prefix="/menu",
    tags=["Menu"]
)

@router.post("/", response_model=schema.MenuItem, status_code=status.HTTP_201_CREATED)
def create_menu_item(request: schema.MenuItemCreate, db: Session = Depends(get_db)):
    """
    Create a new menu item.
    """
    return controller.create(db, request)

@router.get("/by-category", response_model=List[schema.MenuItem], status_code=status.HTTP_200_OK)
def read_menu_by_category(
    category: schema.MenuCategory,
    db: Session = Depends(get_db)
):
    """
    Retrieve menu items filtered by a single category.
    """
    return controller.get_menu_by_category(db, category)

@router.get("/by-name", response_model=List[schema.MenuItem], status_code=status.HTTP_200_OK)
def search_by_name(
    name: str,
    db: Session = Depends(get_db)
):
    """
    Retrieve menu items filtered by a partial, case-insensitive name match.
    """
    return controller.search_by_name(db, name)


@router.get("/", response_model=List[schema.MenuItem])
def read_all_menu_items(db: Session = Depends(get_db)):
    """
    Retrieve all menu items.
    """
    return controller.read_all(db)

@router.get("/{item_id}", response_model=schema.MenuItem)
def read_one_menu_item(item_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific menu item by its ID.
    """
    return controller.read_one(db, item_id)

@router.put("/{item_id}", response_model=schema.MenuItem)
def update_menu_item(item_id: int, request: schema.MenuItemUpdate, db: Session = Depends(get_db)):
    """
    Update a specific menu item by its ID.
    """
    return controller.update(db, item_id, request)

@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_menu_item(item_id: int, db: Session = Depends(get_db)):
    """
    Delete a specific menu item by its ID.
    """
    return controller.delete(db, item_id)