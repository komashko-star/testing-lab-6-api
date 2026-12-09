import pytest
from errors import RejectionReason
from models import OrderItem, DeliveryZone
from service import calculate_cost, weight_surcharge, get_base_cost, validate_pickup, validate_weight


@pytest.mark.parametrize("weight,expected", [(0.5, 0), (5.0, 0), (5.01, 50), (7.5, 150), (30.0, 1250)])
def test_weight_surcharge(weight, expected):
    assert weight_surcharge(weight) == expected


@pytest.mark.parametrize("zone,expected", [
    (DeliveryZone.LOCAL, 300),
    (DeliveryZone.REGIONAL, 500),
    (DeliveryZone.REMOTE, 800,),
])
def test_weight_surcharge(zone, expected):
    assert get_base_cost(zone) == expected


@pytest.mark.parametrize("zone,order_cost,weight,expected", [
    (DeliveryZone.LOCAL, 100, 5, 300),
    (DeliveryZone.LOCAL, 4999, 5, 300),
    (DeliveryZone.LOCAL, 5000, 5, 0),
    (DeliveryZone.LOCAL, 4999, 6, 350),
    (DeliveryZone.LOCAL, 5000, 6, 0),
    (DeliveryZone.REGIONAL, 7999, 5, 500),
    (DeliveryZone.REGIONAL, 8000, 5, 0),
    (DeliveryZone.REMOTE, 1_000_000, 5, 800),
])
def test_calculate_cost(zone, order_cost, weight, expected):
    assert calculate_cost(zone, order_cost, weight) == expected


@pytest.mark.parametrize("weight,expected", [
    (0, RejectionReason.WEIGHT_INVALID),
    (-1, RejectionReason.WEIGHT_INVALID),
    (30, None),
    (30.1, RejectionReason.WEIGHT_TOO_HEAVY),
])
def test_validate_weight(weight, expected):
    assert validate_weight(weight) == expected


def test_validate_pickup_rejects():
    items = (OrderItem("1"), OrderItem("2", pickup_only=True))
    assert validate_pickup(items) == RejectionReason.PICKUP_ONLY_PRESENT