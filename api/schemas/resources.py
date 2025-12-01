from pydantic import BaseModel, constr
from typing import Optional


# Defines the common fields.
class ResourceBase(BaseModel):
    name: constr(max_length=100)
    default_unit: constr(max_length=20)
    resource_quantity: float

    class ConfigDict:
        from_attributes = True

# Used for POST requests.
class ResourceCreate(ResourceBase):
    pass


# Used for PUT requests.
class ResourceUpdate(BaseModel):
    name: Optional[constr(max_length=100)] = None
    default_unit: Optional[constr(max_length=20)] = None
    resource_quantity: Optional[int] = 0.00


# Used for GET requests.
class Resource(ResourceBase):
    resource_id: int
    resource_quantity: float
    pass
    
    class ConfigDict:
        from_attributes = True