from ..models.resources import Resource
from ..schemas.resources import ResourceCreate, ResourceUpdate
from sqlalchemy.orm import Session
from sqlalchemy.exc import NoResultFound
from fastapi import HTTPException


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
