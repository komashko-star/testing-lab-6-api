import pytest
import sys
from fastapi.testclient import TestClient

from errors import GeoServiceError
from models import DeliveryZone
from main import create_app



class GeoMock:
    def __init__(self, zone: DeliveryZone | Exception):
        self._zone = zone
        self.calls: list[str] = []

    async def resolve_zone(self, address: str) -> DeliveryZone:
        self.calls.append(address)
        if isinstance(self._zone, Exception):
            raise self._zone
        return self._zone


@pytest.fixture
def make_client():
    def _make(zone):
        mock = GeoMock(zone)
        return TestClient(create_app(geo_service=mock)), mock
    return _make

def test_success_local_with_surcharge(make_client):
    client, _ = make_client(DeliveryZone.LOCAL)
    resp = client.post("/api/deliverycalculate", json={
        "order_id": "123", "delivery_address": "ул. Иванова, д. Важный",
        "order_cost": 4999, "weight": 7,
        "items": [{"id": "1", "pickup_only": False}],
    })
    assert resp.status_code == 200
    assert resp.json() == {
        "status": "success", "order_id": "123", "zone": "LOCAL",
        "weight": 7, "delivery_cost": 400,
    }


def test_weight_invalid_geo_not_called(make_client):
    client, fake = make_client(DeliveryZone.LOCAL)
    resp = client.post("/api/deliverycalculate", json={
        "order_id": "123", "delivery_address": "ул. Иванова, д. Важный",
        "order_cost": 4999, "weight": 0, "items": [{"id": "1234", "pickup_only": False}],
    })
    assert resp.status_code == 422
    assert resp.json()["reason"] == "WEIGHT_INVALID"
    assert fake.calls == []


def test_weight_too_heavy(make_client):
    client, fake = make_client(DeliveryZone.LOCAL)
    resp = client.post("/api/deliverycalculate", json={
        "order_id": "123", "delivery_address": "ул. Иванова, д. Важный",
        "order_cost": 4999, "weight": 30.1, "items": [{"id": "1234", "pickup_only": False}],
    })
    assert resp.status_code == 422
    assert resp.json()["reason"] == "WEIGHT_TOO_HEAVY"
    assert fake.calls == []


def test_no_delivery_of_item_with_pickup_only(make_client):
    client, fake = make_client(DeliveryZone.LOCAL)
    resp = client.post("/api/deliverycalculate", json={
        "order_id": "123", "delivery_address": "ул. Иванова, д. Важный",
        "order_cost": 4999, "weight": 10, "items": [{"id": "1234", "pickup_only": True}],
    })
    assert resp.status_code == 422
    assert resp.json()["reason"] == "PICKUP_ONLY_PRESENT"
    assert fake.calls == []


def test_geo_error_mapped_to_rejection(make_client):
    client, _ = make_client(GeoServiceError("ga-ga-ga-ga-ga-ga"))
    resp = client.post("/api/deliverycalculate", json={
        "order_id": "123", "delivery_address": "ул. Иванова, д. Важный",
        "order_cost": 4999, "weight": 10, "items": [{"id": "1234", "pickup_only": False}],
    })
    assert resp.status_code == 500
    assert resp.json()["reason"] == "GEO_SERVICE_ERROR"
