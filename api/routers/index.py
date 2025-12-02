from fastapi import APIRouter, FastAPI
from .orders import router as orders_router
from .order_details import router as order_details_router
from .menu import router as menu_router
from .customer import router as customer_router
from .recipes import router as recipes_router
from .resources import router as resources_router
from .reviews import router as reviews_router

api_router = APIRouter(
    prefix="/api/v1"
)

api_router.include_router(orders_router)
api_router.include_router(order_details_router)
api_router.include_router(menu_router)
api_router.include_router(customer_router)
api_router.include_router(recipes_router)
api_router.include_router(resources_router)
api_router.include_router(reviews_router)

def load_routes(app: FastAPI):
    app.include_router(api_router)
