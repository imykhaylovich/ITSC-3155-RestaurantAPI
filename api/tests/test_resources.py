from ..dependencies.database import Base
from ..models.resources import Resource
from ..models.recipes import Recipe
from ..controllers import resources as controller
from ..schemas.resources import ResourceCreate, ResourceUpdate
from sqlalchemy import text, create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus

class conf:
    db_host = "localhost"
    db_name = "testdb"
    db_port = 3306
    db_user = "root"
    db_password = "Birth2011!"

SQLALCHEMY_DATABASE_URL = (
    f"mysql+pymysql://{conf.db_user}:{quote_plus(conf.db_password)}"
    f"@{conf.db_host}:{conf.db_port}/{conf.db_name}?charset=utf8mb4"
)

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --------------------------
# CREATE TABLES IN testdb
# --------------------------
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Clean table before testing
db.execute(text("DELETE FROM resources"))
db.execute(text("ALTER TABLE resources AUTO_INCREMENT = 1"))
db.commit()


# -------- TEST FUNCTIONS --------
def test_add(name: str, unit: str, quantity: float):
    new_resource = ResourceCreate(name=name, default_unit=unit, resource_quantity=quantity)
    added = controller.add(db, new_resource)
    print("Added:", added.resource_id, added.name)
    return added.resource_id

def test_get_all():
    resources = controller.get_all(db)
    print("All resources:", [(r.resource_id, r.name, r.stock_quantity) for r in resources])
    return resources

def test_get_by_id(resource_id: int):
    res = controller.get_by_id(db, resource_id)
    print("Get by ID:", res.resource_id, res.name, res.stock_quantity)
    return res

def test_get_by_name(name: str):
    resource = controller.get_by_name(db, name)
    print("Fetched by name:", resource.resource_id, resource.name)
    return resource.resource_id

def test_update(resource_id: int, name: str = None, unit: str = None, quantity: float = None):
    update_data = ResourceUpdate(name=name, default_unit=unit, resource_quantity=quantity)
    updated = controller.update(db, resource_id, update_data)
    print("Updated:", updated.resource_id, updated.name, updated.stock_quantity)
    return updated

def test_delete(resource_id: int):
    deleted = controller.delete(db, resource_id)
    print("Deleted:", deleted.resource_id, deleted.name)
    return deleted

# --------- MAIN EXECUTE ---------
if __name__ == "__main__":

    # Add resources
    r1_id = test_add("spice", "kg", 10)
    try:
        test_add("spice", "kg", 10)  # duplicate
    except IntegrityError:
        print("Duplicate rejected as expected")
        db.rollback()

    r2_id = test_add("sugar", "kg", 10)

    # Get all
    test_get_all()

    # Get by name
    fetched_id = test_get_by_name("spice")
    assert fetched_id == r1_id, "Fetched ID should match added resource"

    # Get by ID
    test_get_by_id(r1_id)
    test_get_by_id(r2_id)

    # Update
    test_update(r1_id, name="cinnamon", quantity=15)

    # Delete
    test_delete(r2_id)

    # Final list
    test_get_all()

db.close()