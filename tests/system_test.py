import respx
from fastapi.testclient import TestClient

from main import create_app

GEO = "http://geo.test"


def _client():
    return TestClient(create_app(geo_service=__import__(
        "geo_client", fromlist=["HttpGeoService"]
    ).HttpGeoService(base_url=GEO)))


@respx.mock
def test_s1_local_with_surcharge():
    respx.post(f"{GEO}/geo/zone").respond(200, json={"zone": "LOCAL"})
    resp = _client().post("/api/deliverycalculate", json={
        "order_id": "123", "delivery_address": "ул. Иванова, д. Важный",
        "order_cost": 4999, "weight": 7,
        "items": [{"id": "1", "pickup_only": False}],
    })
    body = resp.json()
    assert body["zone"] == "LOCAL" and body["delivery_cost"] == 400


@respx.mock
def test_s2_regional_free():
    respx.post(f"{GEO}/geo/zone").respond(200, json={"zone": "REGIONAL"})
    resp = _client().post("/api/deliverycalculate", json={
        "order_id": "123", "delivery_address": "ул. Иванова, д. Важный",
        "order_cost": 8000, "weight": 10, "items": [{"id": "1234", "pickup_only": False}],
    })
    assert resp.json()["delivery_cost"] == 0


@respx.mock
def test_s3_geo_service_failed():
    respx.post(f"{GEO}/geo/zone").respond(500, json={"status": "error"})
    resp = _client().post("/api/deliverycalculate", json={
        "order_id": "123", "delivery_address": "ул. Иванова, д. Важный",
        "order_cost": 4999, "weight": 10, "items": [{"id": "1234", "pickup_only": False}],
    })
    assert resp.status_code == 500
    assert resp.json()["reason"] == "GEO_SERVICE_ERROR"


@respx.mock
def test_s4_pickup_only_does_not_call_geo():
    geo_route = respx.post(f"{GEO}/geo/zone").respond(200, json={"zone": "LOCAL"})
    resp = _client().post("/api/deliverycalculate", json={
        "order_id": "123", "delivery_address": "ул. Иванова, д. Важный",
        "order_cost": 4999, "weight": 10, "items": [{"id": "1234", "pickup_only": True}],
    })
    assert resp.json()["reason"] == "PICKUP_ONLY_PRESENT"
    assert geo_route.call_count == 0
