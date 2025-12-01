from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..schemas.recipes import RecipeCreate, RecipeUpdate, Recipe as RecipeSchema
from ..dependencies.database import get_db
from ..controllers import recipes as controller  
from ..models.recipes import Recipe
from decimal import Decimal

router = APIRouter(
    prefix="/recipes",
    tags=["Recipes"]
)

# Add a new recipe
@router.post("/", response_model=RecipeSchema)
def add(recipe: RecipeCreate, db: Session = Depends(get_db)):
    return controller.add(db, recipe)

# Get all recipes
@router.get("/", response_model=list[RecipeSchema])
def get_all(db: Session = Depends(get_db)):
    return controller.get_all(db)

# Get recipe by name
@router.get("/by-menu-name/{name}", response_model=list[RecipeSchema])
def get_recipe_by_menu_name(name: str, db: Session = Depends(get_db)):
    return controller.get_by_menu_name(db, name)

# Get recipe by ID
@router.get("/{recipe_id}", response_model=RecipeSchema)
def get_by_id(recipe_id: int, db: Session = Depends(get_db)):
    res = controller.get_by_id(db, recipe_id)
    if not res:
        raise HTTPException(status_code=404, detail="recipe not found")
    return res

# Update a recipe
@router.put("/{recipe_id}", response_model=RecipeSchema)
def update(recipe_id: int, recipe_data: RecipeUpdate, db: Session = Depends(get_db)):
    try:
        return controller.update(db, recipe_id, recipe_data)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
    
# Delete a recipe
@router.delete("/{recipe_id}", response_model=RecipeSchema)
def delete_recipe(recipe_id: int, db: Session = Depends(get_db)):
    try:
        return controller.delete(db, recipe_id)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
