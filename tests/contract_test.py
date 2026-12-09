import json

import pytest
import respx
import httpx

from errors import GeoServiceError, GeoZoneUnknownError
from models import DeliveryZone
from geo_client import HttpGeoService

GEO = "http://geo.test"


@pytest.mark.asyncio
@respx.mock
async def test_geo_request_format():
    route = respx.post(f"{GEO}/geo/zone").respond(200, json={"zone": "LOCAL"})
    zone = await HttpGeoService(base_url=GEO).resolve_zone("ул. Иванова, д. Важный")

    sent = json.loads(route.calls.last.request.content)
    assert sent == {"address": "ул. Иванова, д. Важный"}
    assert route.calls.last.request.headers["content-type"].startswith("application/json")

@pytest.mark.asyncio
@respx.mock
async def test_geo_request_parse_local():
    route = respx.post(f"{GEO}/geo/zone").respond(200, json={"zone": "LOCAL"})
    zone = await HttpGeoService(base_url=GEO).resolve_zone("ул. Иванова, д. Важный")

    assert zone == DeliveryZone.LOCAL
    

@pytest.mark.asyncio
@respx.mock
async def test_geo_unknown_zone():
    respx.post(f"{GEO}/geo/zone").respond(200, json={"zone": "MOON"})
    with pytest.raises(GeoZoneUnknownError):
        await HttpGeoService(base_url=GEO).resolve_zone("ул. Иванова, д. Важный")


@pytest.mark.asyncio
@respx.mock
async def test_geo_5xx_maps_to_service_error():
    respx.post(f"{GEO}/geo/zone").respond(500)
    with pytest.raises(GeoServiceError):
        await HttpGeoService(base_url=GEO).resolve_zone("ул. Иванова, д. Важный")

