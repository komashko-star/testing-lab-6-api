import math

from geo_client import GeoService
from constants import FREE_THRESHOLD, BASE_TARIFF
from errors import GeoServiceError, GeoZoneUnknownError, RejectionReason
from models import DeliveryOffer, DeliveryRequest, Rejection, OrderItem, DeliveryZone


def weight_surcharge(weight: float) -> int:
    if weight <= 5:
        return 0
    return math.ceil(weight - 5) * 50

def get_base_cost(zone: DeliveryZone) -> int:
    return BASE_TARIFF[zone]

def calculate_cost(zone: DeliveryZone, order_cost: float, weight: float) -> int:
    threshold = FREE_THRESHOLD[zone]
    if not zone == DeliveryZone.REMOTE and order_cost >= threshold:
        return 0

    return get_base_cost(zone) + weight_surcharge(weight)


def validate_weight(weight: float) -> RejectionReason | None:
    if weight <= 0:
        return RejectionReason.WEIGHT_INVALID
    if weight > 30:
        return RejectionReason.WEIGHT_TOO_HEAVY
    return None


def validate_order_cost(cost: float) -> RejectionReason | None:
    return RejectionReason.ORDER_COST_INVALID if cost < 0 else None


def validate_pickup(items: tuple[OrderItem, ...]) -> RejectionReason | None:
    if any(i.pickup_only for i in items):
        return RejectionReason.PICKUP_ONLY_PRESENT
    return None

class DeliveryService:
    def __init__(self, geo: GeoService) -> None:
        self._geo = geo

    async def calculate(self, req: DeliveryRequest) -> DeliveryOffer | Rejection:
        reason = (
            validate_weight(req.weight)
            or validate_order_cost(req.order_cost)
            or validate_pickup(req.items)
        )
        if reason is not None:
            return Rejection(order_id=req.order_id, reason=reason)

        try:
            zone = await self._geo.resolve_zone(req.address)
        except GeoZoneUnknownError:
            return Rejection(req.order_id, RejectionReason.GEO_ZONE_UNKNOWN)
        except GeoServiceError:
            return Rejection(req.order_id, RejectionReason.GEO_SERVICE_ERROR)

        return DeliveryOffer(
            order_id=req.order_id,
            zone=zone,
            weight=req.weight,
            delivery_cost=calculate_cost(zone, req.order_cost, req.weight),
        )
