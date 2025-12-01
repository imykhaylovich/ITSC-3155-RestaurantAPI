from ..models.recipes import Recipe
from ..models.menu import Menu
from ..schemas.recipes import RecipeCreate, RecipeUpdate
from sqlalchemy.orm import Session
from fastapi import HTTPException


# CREATE
def add(db: Session, data: RecipeCreate):
    db_recipe = Recipe(
        menu_id=data.menu_id,
        resource_id=data.resource_id,
        amount=data.amount,
        unit=data.unit
    )

    db.add(db_recipe)
    db.commit()
    db.refresh(db_recipe)
    return db_recipe


# READ ALL
def get_all(db: Session):
    return db.query(Recipe).all()


# READ BY ID
def get_by_id(db: Session, recipe_id: int):
    recipe = db.query(Recipe).filter(Recipe.recipe_id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe


# READ BY MENU NAME (fixed)
def get_by_menu_name(db: Session, name: str):
    menu = db.query(Menu).filter(Menu.name == name).first()
    if not menu:
        raise HTTPException(status_code=404, detail=f"Menu '{name}' not found")

    # return all recipes attached to that menu_id
    return db.query(Recipe).filter(Recipe.menu_id == menu.menu_id).all()


# UPDATE
def update(db: Session, recipe_id: int, data: RecipeUpdate):
    recipe = db.query(Recipe).filter(Recipe.recipe_id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")

    update_data = data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(recipe, key, value)

    db.commit()
    db.refresh(recipe)
    return recipe


# DELETE
def delete(db: Session, recipe_id: int):
    recipe = db.query(Recipe).filter(Recipe.recipe_id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")

    db.delete(recipe)
    db.commit()
    return recipe
