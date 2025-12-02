from ..models.resources import Resource
from ..schemas.resources import ResourceCreate, ResourceUpdate
from sqlalchemy.orm import Session
from sqlalchemy.exc import NoResultFound
from fastapi import HTTPException
from sqlalchemy import update as sql_update


def add(db: Session, resource: ResourceCreate):
    db_resource = Resource(
        name=resource.name,
        default_unit=resource.default_unit,
        resource_quantity=resource.resource_quantity
    )
    db.add(db_resource)
    db.commit()
    db.refresh(db_resource)
    return db_resource

# READ ALL
def get_all(db: Session):
    return db.query(Resource).all()

# READ BY ID
def get_by_id(db: Session, resource_id: int):
    return db.query(Resource).filter(Resource.resource_id == resource_id).first()

def get_low_stock_resources(db: Session, threshold: float = 3.0):
    """
    Retrieves a list of resources whose quantity is at or below the specified threshold.
    """
    try:
        # Query for Resources where resource_quantity is less than or equal to the threshold
        low_stock_items = (
            db.query(Resource)
            .filter(Resource.resource_quantity <= threshold)
            .all()
        )
        return low_stock_items
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while checking inventory: {str(e)}"
        )

# READ BY NAME
def get_by_name(db: Session, name: str):
    resource = db.query(Resource).filter(Resource.name == name).first()
    if not resource:
        raise NoResultFound(f"Resource with name '{name}' not found")
    return resource

# UPDATE
def update(db: Session, resource_id: int, resource_data: ResourceCreate):
    resource = db.query(Resource).filter(Resource.resource_id == resource_id).first()
    if not resource:
        raise NoResultFound(f"Resource with id '{resource_id}' not found")

    # Update fields only if the new value is not None
    if resource_data.name is not None:
        resource.name = resource_data.name
    if resource_data.default_unit is not None:
        resource.default_unit = resource_data.default_unit
    if resource_data.resource_quantity is not None:
        resource.resource_quantity = resource_data.resource_quantity

    db.commit()
    db.refresh(resource)
    return resource

# DELETE
def delete(db: Session, resource_id: int):
    db_resource = db.query(Resource).filter(Resource.resource_id == resource_id).first()
    if not db_resource:
        raise NoResultFound(f"Resource {resource_id} not found")
    db.delete(db_resource)
    db.commit()
    return db_resource

def populate_all_resources(db: Session, quantity: float):
    """
    Populates all existing resources with a specified quantity for testing.
    
    Args:
        db: The database session.
        quantity: The quantity to set for all resources.
        
    Returns:
        The total number of resources updated.
    """
    if quantity < 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity cannot be negative."
        )

    try:
        # Use a bulk update statement for better performance
        # We use synchronize_session='fetch' to ensure the database executes the update
        # and returns the number of rows affected.
        statement = (
            sql_update(Resource)
            .values(resource_quantity=quantity)
        )
        
        result = db.execute(statement)
        rows_updated = result.rowcount
        db.commit()
        
        return rows_updated
    
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred during bulk update: {str(e)}"
        )
    
