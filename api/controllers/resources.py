from ..models.resources import Resource
from ..schemas.resources import ResourceCreate, ResourceUpdate
from sqlalchemy.orm import Session
from sqlalchemy.exc import NoResultFound


def add(db: Session, resource: ResourceCreate):
    db_resource = Resource(
        name=resource.name,
        default_unit=resource.default_unit,
        stock_quantity=resource.resource_quantity  # map schema field to model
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
def update(db: Session, resource_id: int, resource: ResourceUpdate):
    db_resource = db.query(Resource).filter(Resource.resource_id == resource_id).first()
    if not db_resource:
        raise NoResultFound(f"Resource {resource_id} not found")
    if resource.name:
        db_resource.name = resource.name
    if resource.default_unit:
        db_resource.default_unit = resource.default_unit
    if resource.resource_quantity is not None:
        db_resource.stock_quantity = resource.resource_quantity
    db.commit()
    db.refresh(db_resource)
    return db_resource

# DELETE
def delete(db: Session, resource_id: int):
    db_resource = db.query(Resource).filter(Resource.resource_id == resource_id).first()
    if not db_resource:
        raise NoResultFound(f"Resource {resource_id} not found")
    db.delete(db_resource)
    db.commit()
    return db_resource
