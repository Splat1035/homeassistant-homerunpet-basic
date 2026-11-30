
"""HomerunPET configuration flow."""

import uuid

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import HomerunPetApi
from .const import (
    CONF_CLIENT_DEVICE_ID,
    CONF_DEVICE_SERIAL,
    CONF_LOGIN_DEVICE_ID,
    DOMAIN,
)


class HomerunPetConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow."""

    VERSION = 1

    def __init__(self):
        """Initialize the config flow."""
        self._data = {}
        self._api = None
        self._families = []
        self._devices = []

    async def async_step_user(self, user_input=None):
        """Collect credentials and discover families."""
        errors = {}

        if user_input is not None:
            self._data = {
                **user_input,
                CONF_LOGIN_DEVICE_ID: str(uuid.uuid4()),
                CONF_CLIENT_DEVICE_ID: str(uuid.uuid4()),
            }

            self._api = HomerunPetApi(
                session=async_get_clientsession(self.hass),
                email=self._data[CONF_EMAIL],
                password=self._data[CONF_PASSWORD],
                login_device_id=self._data[CONF_LOGIN_DEVICE_ID],
                client_device_id=self._data[CONF_CLIENT_DEVICE_ID],
            )

            try:
                await self._api.login()
                self._families = await self._api.get_families()

                if not self._families:
                    errors["base"] = "no_families"
                elif len(self._families) == 1:
                    return await self.async_step_family(
                        {"family_id": self._families[0]["id"]}
                    )
                else:
                    return await self.async_step_family()

            except Exception:
                errors["base"] = "cannot_connect"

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

    async def async_step_family(self, user_input=None):
        """Select a family and discover its supported devices."""
        if user_input is not None:
            family_id = int(user_input["family_id"])

            try:
                self._devices = await self._api.get_devices(family_id)

                supported_devices = [
                    device
                    for device in self._devices
                    if self._api.is_supported_device(device)
                ]

                if not supported_devices:
                    return self.async_abort(reason="no_supported_devices")

                self._devices = supported_devices

                if len(self._devices) == 1:
                    return await self.async_step_device(
                        {"device_serial": self._devices[0]["deviceSerial"]}
                    )

                return await self.async_step_device()

            except Exception:
                return self.async_abort(reason="cannot_connect")

        family_options = {
            str(family["id"]): family.get(
                "name",
                f'Family {family["id"]}',
            )
            for family in self._families
            if family.get("id") is not None
        }

        schema = vol.Schema(
            {
                vol.Required("family_id"): vol.In(family_options),
            }
        )

        return self.async_show_form(
            step_id="family",
            data_schema=schema,
        )

    async def async_step_device(self, user_input=None):
        """Select a supported HomerunPET device."""
        if user_input is not None:
            device_serial = user_input["device_serial"]

            device = next(
                (
                    item
                    for item in self._devices
                    if item["deviceSerial"] == device_serial
                ),
                None,
            )

            if device is None:
                return self.async_abort(reason="cannot_connect")

            await self.async_set_unique_id(device_serial)
            self._abort_if_unique_id_configured()

            entry_data = {
                **self._data,
                CONF_DEVICE_SERIAL: device_serial,
                "device_name": device.get("deviceName", "HomerunPET"),
                "device_id": device.get("id"),
                "family_id": device.get("familyId"),
                "family_name": device.get("familyName"),
                "product_id": device.get("devicesProductId"),
                "model_id": device.get("devicesModelId"),
                "model": device.get("model", "CS106"),
                "device_category": device.get("deviceCategory"),
            }

            return self.async_create_entry(
                title=entry_data["device_name"],
                data=entry_data,
            )

        device_options = {
            device["deviceSerial"]: (
                f'{device.get("deviceName", "HomerunPET")} '
                f'({device["deviceSerial"]})'
            )
            for device in self._devices
        }

        schema = vol.Schema(
            {
                vol.Required("device_serial"): vol.In(device_options),
            }
        )

        return self.async_show_form(
            step_id="device",
            data_schema=schema,
        )
