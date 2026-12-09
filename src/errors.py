from enum import Enum


class RejectionReason(str, Enum):
    WEIGHT_INVALID = "WEIGHT_INVALID"
    WEIGHT_TOO_HEAVY = "WEIGHT_TOO_HEAVY"
    PICKUP_ONLY_PRESENT = "PICKUP_ONLY_PRESENT"
    ORDER_COST_INVALID = "ORDER_COST_INVALID"
    GEO_SERVICE_ERROR = "GEO_SERVICE_ERROR"
    GEO_ZONE_UNKNOWN = "GEO_ZONE_UNKNOWN"


class GeoServiceError(Exception):
    """Сетевая/5xx ошибка внешнего Geo Service."""


class GeoZoneUnknownError(Exception):
    """Geo Service вернул зону, которой нет в нашей модели."""
