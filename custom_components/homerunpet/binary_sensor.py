
"""HomerunPET binary sensors."""

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


SENSORS = {
    "drum": {
        "name": "Dome Litter",
        "icon": "mdi:cat",
    },
    "sand_bucket": {
        "name": "Refill Tank",
        "icon": "mdi:package-variant",
    },
    "dustbin": {
        "name": "Waste Bin",
        "icon": "mdi:trash-can",
    },
    "bin_out": {
        "name": "Waste Drawer",
        "icon": "mdi:trash-can-alert",
    },
    "cover_off": {
        "name": "Top Cover",
        "icon": "mdi:lid",
    },
}

EXCEPTION_KEYS = {
    "bin_out": "catLitterBox_text_dustbinOut",
    "cover_off": (
        "catLitterBox_text_upperCoverNotInstalledPlacedCorrectlyPleaseCheck"
    ),
}

LITTER_FIELDS = {
    "drum": "Drum",
    "sand_bucket": "SandBucket",
    "dustbin": "Dustbin",
}


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up HomerunPET binary sensors."""

    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]

    async_add_entities(
        HomerunPetBinarySensor(
            coordinator,
            key,
            description,
            entry,
        )
        for key, description in SENSORS.items()
    )


class HomerunPetBinarySensor(CoordinatorEntity, BinarySensorEntity):
    """Representation of a HomerunPET binary sensor."""

    def __init__(self, coordinator, key, description, entry):
        super().__init__(coordinator)

        self.key = key
        self.entry = entry

        self._attr_name = description["name"]
        self._attr_unique_id = (
            f"{coordinator.api.device_serial}_{key}"
        )
        self._attr_icon = description["icon"]
        self._attr_device_class = BinarySensorDeviceClass.PROBLEM
        self._attr_has_entity_name = True

    @property
    def device_info(self):
        """Return device information."""

        return DeviceInfo(
            identifiers={
                (DOMAIN, self.coordinator.api.device_serial)
            },
            name=self.entry.data.get("device_name", "HomerunPET"),
            manufacturer="HomerunPET",
            model=self.entry.data.get("model", "CS106"),
            serial_number=self.coordinator.api.device_serial,
        )

    @property
    def is_on(self):
        """Return True when the sensor indicates a problem."""

        coordinator_data = self.coordinator.data or {}

        if self.key in LITTER_FIELDS:
            litter = coordinator_data.get("litter") or {}
            field = LITTER_FIELDS[self.key]
            value = litter.get(field)

            if value is None:
                return None

            # API True = sufficient; API False = problem.
            return not value

        exceptions = coordinator_data.get("exceptions") or []
        exception_key = EXCEPTION_KEYS[self.key]

        return any(
            isinstance(exception, dict)
            and exception.get("detailsTopKey") == exception_key
            for exception in exceptions
        )
