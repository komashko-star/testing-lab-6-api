from typing import Literal, Union

from pydantic import BaseModel, Field

from models import DeliveryZone
from errors import RejectionReason


class OrderItemSchema(BaseModel):
    id: str
    pickup_only: bool = False


class DeliveryRequestSchema(BaseModel):
    order_id: str
    delivery_address: str
    order_cost: float = Field(ge=0)
    weight: float
    items: list[OrderItemSchema]


class DeliveryOfferSchema(BaseModel):
    status: Literal["success"] = "success"
    order_id: str
    zone: DeliveryZone
    weight: float
    delivery_cost: int


class RejectionSchema(BaseModel):
    status: Literal["error"] = "error"
    order_id: str
    reason: RejectionReason


DeliveryResponse = Union[DeliveryOfferSchema, RejectionSchema]
