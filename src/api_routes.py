from fastapi import APIRouter, Depends, Request, Response
from starlette import status

from models import DeliveryOffer, DeliveryRequest, OrderItem, Rejection
from errors import RejectionReason
from service import DeliveryService
from api_schema import (
    DeliveryOfferSchema,
    DeliveryRequestSchema,
    DeliveryResponse,
    RejectionSchema,
)

router = APIRouter(prefix="/api")


def get_service(request: Request) -> DeliveryService:
    return request.app.state.delivery_service


@router.post("/deliverycalculate", response_model=DeliveryResponse)
async def calculate_offer(
    payload: DeliveryRequestSchema,
    response: Response,
    service: DeliveryService = Depends(get_service),
) -> DeliveryResponse:
    req = DeliveryRequest(
        order_id=payload.order_id,
        address=payload.delivery_address,
        order_cost=payload.order_cost,
        weight=payload.weight,
        items=tuple(OrderItem(id=i.id, pickup_only=i.pickup_only) for i in payload.items),
    )
    result = await service.calculate(req)

    if isinstance(result, Rejection):
        response.status_code = (status.HTTP_500_INTERNAL_SERVER_ERROR
            if result.reason == RejectionReason.GEO_SERVICE_ERROR 
            else status.HTTP_422_UNPROCESSABLE_CONTENT
        )
        return RejectionSchema(order_id=result.order_id, reason=result.reason)

    assert isinstance(result, DeliveryOffer)
    response.status_code = status.HTTP_200_OK
    return DeliveryOfferSchema(
        order_id=result.order_id,
        zone=result.zone,
        weight=result.weight,
        delivery_cost=result.delivery_cost,
    )
