from typing import Protocol

import httpx

from errors import GeoServiceError, GeoZoneUnknownError
from models import DeliveryZone


class GeoService(Protocol):
    async def resolve_zone(self, address: str) -> DeliveryZone: ...


class HttpGeoService:
    def __init__(self, base_url: str, timeout: float = 2.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    async def resolve_zone(self, address: str) -> DeliveryZone:
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.post(
                    f"{self._base_url}/geo/zone",
                    json={"address": address},
                )
                resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise GeoServiceError(str(exc)) from exc

        raw = resp.json().get("zone")
        try:
            return DeliveryZone(raw)
        except ValueError as exc:
            raise GeoZoneUnknownError(str(raw)) from exc