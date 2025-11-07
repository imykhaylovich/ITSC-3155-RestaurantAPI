# api/models/model_loader.py

# Import all models so that SQLAlchemy's Base knows about them
from .customer import Customer
from .orders import Order
from .order_details import OrderDetail
from .menu import Menu
from .payment import Payment
from .promotions import Promotion
from .reviews import Review
from .recipes import Recipe
from .resources import Resource

from ..dependencies.database import Base, engine


def init_models():
    """
    Ensures all models are registered with SQLAlchemy and creates tables.
    """
    Base.metadata.create_all(bind=engine)