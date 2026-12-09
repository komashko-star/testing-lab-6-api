from dataclasses import dataclass
from enum import Enum


class DeliveryZone(str, Enum):
    LOCAL = "LOCAL"
    REGIONAL = "REGIONAL"
    REMOTE = "REMOTE"


@dataclass(frozen=True)
class OrderItem:
    id: str
    pickup_only: bool = False


@dataclass(frozen=True)
class DeliveryRequest:
    order_id: str
    address: str
    order_cost: float
    weight: float
    items: tuple[OrderItem, ...]


@dataclass(frozen=True)
class DeliveryOffer:
    order_id: str
    zone: DeliveryZone
    weight: float
    delivery_cost: int


@dataclass(frozen=True)
class Rejection:
    order_id: str
    reason: "RejectionReason"
