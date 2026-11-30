
"""HomerunPET configuration flow."""

import uuid

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import HomerunPetApi
from .const import (
    CONF_CLIENT_DEVICE_ID,
    CONF_DEVICE_SERIAL,
    CONF_LOGIN_DEVICE_ID,
    DEFAULT_DEVICE_SERIAL,
    DOMAIN,
)


async def validate_input(hass: HomeAssistant, data: dict):
    """Validate the user's HomerunPET credentials."""

    api = HomerunPetApi(
        session=async_get_clientsession(hass),
        email=data[CONF_EMAIL],
        password=data[CONF_PASSWORD],
        login_device_id=data[CONF_LOGIN_DEVICE_ID],
        client_device_id=data[CONF_CLIENT_DEVICE_ID],
        device_serial=data[CONF_DEVICE_SERIAL],
    )

    await api.login()

    return True


class HomerunPetConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            data = {
                **user_input,
                CONF_DEVICE_SERIAL: DEFAULT_DEVICE_SERIAL,
                CONF_LOGIN_DEVICE_ID: str(uuid.uuid4()),
                CONF_CLIENT_DEVICE_ID: str(uuid.uuid4()),
            }

            try:
                await validate_input(self.hass, data)
            except Exception:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(DEFAULT_DEVICE_SERIAL)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title="HomerunPET CS106",
                    data=data,
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_EMAIL): str,
                vol.Required(CONF_PASSWORD): str,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )
