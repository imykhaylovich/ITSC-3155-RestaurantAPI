from fastapi import APIRouter, Depends, HTTPException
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
