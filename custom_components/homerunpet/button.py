
"""HomerunPET buttons."""

from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up HomerunPET buttons."""

    data = hass.data[DOMAIN][entry.entry_id]

    async_add_entities(
        [
            HomerunPetCleanButton(data["coordinator"], data["api"]),
            HomerunPetFillButton(data["coordinator"], data["api"]),
        ]
    )


class HomerunPetButtonBase(CoordinatorEntity, ButtonEntity):
    """Base class for HomerunPET buttons."""

    def __init__(self, coordinator, api):
        super().__init__(coordinator)
        self.api = api
        self._attr_has_entity_name = True

    @property
    def device_info(self):
        """Return device information."""

        return DeviceInfo(
            identifiers={(DOMAIN, self.api.device_serial)},
            name="HomerunPET CS106",
            manufacturer="HomerunPET",
            model="CS106",
            serial_number=self.api.device_serial,
        )


class HomerunPetCleanButton(HomerunPetButtonBase):
    """Start a manual cleaning cycle."""

    def __init__(self, coordinator, api):
        super().__init__(coordinator, api)

        self._attr_name = "Clean"
        self._attr_unique_id = f"{api.device_serial}_clean"
        self._attr_icon = "mdi:broom"

    async def async_press(self):
        """Run the clean command."""

        await self.api.clean()
        await self.coordinator.async_request_refresh()


class HomerunPetFillButton(HomerunPetButtonBase):
    """Dispense litter."""

    def __init__(self, coordinator, api):
        super().__init__(coordinator, api)

        self._attr_name = "Fill"
        self._attr_unique_id = f"{api.device_serial}_fill"
        self._attr_icon = "mdi:package-down"

    async def async_press(self):
        """Dispense one portion."""

        await self.api.fill(1)
        await self.coordinator.async_request_refresh()
