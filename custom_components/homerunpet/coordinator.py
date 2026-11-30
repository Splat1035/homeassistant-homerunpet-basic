
"""HomerunPET data coordinator."""

from datetime import timedelta
import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .api import HomerunPetApi
from .const import DOMAIN, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)


class HomerunPetCoordinator(DataUpdateCoordinator):
    """Coordinate HomerunPET updates."""

    def __init__(self, hass: HomeAssistant, api: HomerunPetApi):
        self.api = api

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=UPDATE_INTERVAL),
        )

    async def _async_update_data(self):
        """Fetch current device status."""

        try:
            litter = await self.api.get_litter_margin()
            exceptions = await self.api.get_exceptions()

            return {
                "litter": litter,
                "exceptions": exceptions,
            }

        except Exception as err:
            raise UpdateFailed(
                f"Error communicating with HomerunPET: {err}"
            ) from err
