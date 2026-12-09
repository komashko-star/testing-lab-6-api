import os

from fastapi import FastAPI

from api_routes import router
from service import DeliveryService
from geo_client import GeoService, HttpGeoService


def create_app(geo_service: GeoService | None = None) -> FastAPI:
    app = FastAPI(title="Delivery Cost Service")
    geo = geo_service or HttpGeoService(base_url=os.environ.get("GEO_BASE_URL", "localhost:20818"))
    app.state.delivery_service = DeliveryService(geo=geo)
    app.include_router(router)
    return app


app = create_app()
