from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..schemas.resources import ResourceCreate, ResourceUpdate, Resource as ResourceSchema
from ..dependencies.database import get_db
from ..controllers import resources as controller
from ..models.resources import Resource
from decimal import Decimal

router = APIRouter(
    prefix="/resources",
    tags=["Resources"]
)

# Add a new resource
@router.post("/", response_model=ResourceSchema)
def add(resource: ResourceCreate, db: Session = Depends(get_db)):
    return controller.add(db, resource)

# Get all resources
@router.get("/", response_model=list[ResourceSchema])
def get_all(db: Session = Depends(get_db)):
    return controller.get_all(db)

@router.get("/low-stock", response_model=list[ResourceSchema], summary="Get resources low in stock")
def read_low_stock_resources(
    db: Session = Depends(get_db),
    threshold: float = 3.0 # Allow threshold to be passed as an optional query parameter
):
    """
    Returns a list of all resources whose quantity is at or below the specified threshold. 
    Defaults to 3.0.
    """
    if threshold < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Threshold cannot be negative."
        )
    
    try:
        return controller.get_low_stock_resources(db, threshold)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")
    
# Get resource by name
@router.get("/by-name/{name}", response_model=ResourceSchema)
def get_resource_by_name(name: str, db: Session = Depends(get_db)):
    try:
        return controller.get_by_name(db, name)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

# Get resource by ID
@router.get("/{resource_id}", response_model=ResourceSchema)
def get_by_id(resource_id: int, db: Session = Depends(get_db)):
    res = controller.get_by_id(db, resource_id)
    if not res:
        raise HTTPException(status_code=404, detail="Resource not found")
    return res

# Update a resource
@router.put("/{resource_id}", response_model=ResourceSchema)
def update(resource_id: int, resource_data: ResourceUpdate, db: Session = Depends(get_db)):
    try:
        return controller.update(db, resource_id, resource_data)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
    
# Delete a resource
@router.delete("/{resource_id}", response_model=ResourceSchema)
def delete_resource(resource_id: int, db: Session = Depends(get_db)):
    try:
        return controller.delete(db, resource_id)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
    
@router.put("/populate/{quantity}", status_code=status.HTTP_200_OK, summary="Populate all resources with a quantity)")
def populate_resources_for_testing(quantity: float, db: Session = Depends(get_db)):
    """
    Utility endpoint to set the inventory (resource_quantity) of ALL existing 
    resources to the specified float value for testing purposes.
    """
    try:
        updated_count = controller.populate_all_resources(db, quantity)
        return {
            "message": f"Successfully updated {updated_count} resources.",
            "quantity_set": quantity,
            "updated_count": updated_count
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
