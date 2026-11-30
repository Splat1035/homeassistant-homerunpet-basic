
"""HomerunPET Home Assistant integration."""

import logging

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

_LOGGER = logging.getLogger(__name__)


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

    await hass.config_entries.async_forward_entry_setups(
        entry,
        PLATFORMS,
    )

    async def handle_fill(call: ServiceCall):
        """Dispense the requested number of portions."""

        portions = call.data["portions"]

        if portions not in (1, 2, 3):
            raise HomeAssistantError(
                "Fill portions must be 1, 2, or 3."
            )

        try:
            await api.fill(portions)
            await coordinator.async_request_refresh()
        except Exception as err:
            raise HomeAssistantError(
                f"HomerunPET fill command failed: {err}"
            ) from err

    hass.services.async_register(
        DOMAIN,
        SERVICE_FILL,
        handle_fill,
        schema=vol.Schema(
            {
                vol.Required("portions", default=1): vol.All(
                    cv.positive_int,
                    vol.In([1, 2, 3]),
                )
            }
        ),
    )

    return True


async def async_unload_entry(hass: HomeAssistant, entry):
    """Unload a HomerunPET config entry."""

    unload_ok = await hass.config_entries.async_unload_platforms(
        entry,
        PLATFORMS,
    )

    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

        if not hass.data[DOMAIN]:
            hass.data.pop(DOMAIN)

            hass.services.async_remove(
                DOMAIN,
                SERVICE_FILL,
            )

    return unload_ok
