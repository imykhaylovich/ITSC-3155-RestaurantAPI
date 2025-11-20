from fastapi import APIRouter, FastAPI
from .orders import router as orders_router
from .order_details import router as order_details_router
from .menu import router as menu_router

api_router = APIRouter(
    prefix="/api/v1"
)

api_router.include_router(orders_router)
api_router.include_router(order_details_router)
api_router.include_router(menu_router)

def load_routes(app: FastAPI):
    app.include_router(api_router)
