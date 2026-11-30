
"""HomerunPET Home Assistant integration."""

import voluptuous as vol

from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import HomerunPetApi
from .const import (
    CONF_CLIENT_DEVICE_ID,
    CONF_DEVICE_SERIAL,
    CONF_LOGIN_DEVICE_ID,
    DOMAIN,
    PLATFORMS,
    SERVICE_FILL,
)
from .coordinator import HomerunPetCoordinator


async def _async_handle_fill(hass: HomeAssistant, call: ServiceCall):
    """Dispense litter using the selected HomerunPET device."""

    portions = call.data["portions"]

    if portions not in (1, 2, 3):
        raise HomeAssistantError(
            "Fill portions must be 1, 2, or 3."
        )

    device_serial = call.data.get(CONF_DEVICE_SERIAL)
    entries = hass.data.get(DOMAIN, {})

    if device_serial:
        target = next(
            (
                data
                for data in entries.values()
                if data["api"].device_serial == device_serial
            ),
            None,
        )

        if target is None:
            raise HomeAssistantError(
                f"No configured HomerunPET device found with serial "
                f"{device_serial}."
            )
    else:
        if not entries:
            raise HomeAssistantError(
                "No HomerunPET devices are configured."
            )

        if len(entries) > 1:
            raise HomeAssistantError(
                "Multiple HomerunPET devices are configured. "
                "Specify device_serial."
            )

        target = next(iter(entries.values()))

    try:
        await target["api"].fill(portions)
        await target["coordinator"].async_request_refresh()
    except Exception as err:
        raise HomeAssistantError(
            f"HomerunPET fill command failed: {err}"
        ) from err


async def async_setup_entry(hass: HomeAssistant, entry):
    """Set up HomerunPET from a config entry."""

    session = async_get_clientsession(hass)

    api = HomerunPetApi(
        session=session,
        email=entry.data[CONF_EMAIL],
        password=entry.data[CONF_PASSWORD],
        login_device_id=entry.data[CONF_LOGIN_DEVICE_ID],
        client_device_id=entry.data[CONF_CLIENT_DEVICE_ID],
        device_serial=entry.data[CONF_DEVICE_SERIAL],
    )

    try:
        await api.login()
    except Exception as err:
        raise HomeAssistantError(
            f"Unable to authenticate with HomerunPET: {err}"
        ) from err

    coordinator = HomerunPetCoordinator(hass, api)

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {
        "api": api,
        "coordinator": coordinator,
    }

    if not hass.services.has_service(DOMAIN, SERVICE_FILL):
        hass.services.async_register(
            DOMAIN,
            SERVICE_FILL,
            lambda call: _async_handle_fill(hass, call),
            schema=vol.Schema(
                {
                    vol.Required("portions", default=1): vol.All(
                        cv.positive_int,
                        vol.In([1, 2, 3]),
                    ),
                    vol.Optional(CONF_DEVICE_SERIAL): cv.string,
                }
            ),
        )

    await hass.config_entries.async_forward_entry_setups(
        entry,
        PLATFORMS,
    )

    return True


async def async_unload_entry(hass: HomeAssistant, entry):
    """Unload HomerunPET config entry."""

    unload_ok = await hass.config_entries.async_unload_platforms(
        entry,
        PLATFORMS,
    )

    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

        if not hass.data[DOMAIN]:
            hass.data.pop(DOMAIN)

            if hass.services.has_service(DOMAIN, SERVICE_FILL):
                hass.services.async_remove(
                    DOMAIN,
                    SERVICE_FILL,
                )

    return unload_ok
