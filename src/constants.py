from models import DeliveryZone

BASE_TARIFF: dict[DeliveryZone, int] = {
    DeliveryZone.LOCAL: 300,
    DeliveryZone.REGIONAL: 500,
    DeliveryZone.REMOTE: 800,
}

FREE_THRESHOLD: dict[DeliveryZone, int | None] = {
    DeliveryZone.LOCAL: 5000,
    DeliveryZone.REGIONAL: 8000,
    DeliveryZone.REMOTE: None,
}
