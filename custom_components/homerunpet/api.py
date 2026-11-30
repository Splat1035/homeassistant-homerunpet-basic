
"""HomerunPET cloud API client."""

import hashlib
import json
import time
import uuid

from aiohttp import ClientSession, ClientTimeout


API_BASE = "https://usapi.homerunsmart.com"

# HomerunPET application protocol constants.
APP_KEY = "akbumgokcupum36vh0okfp7hkfz4m2m5"
APP_SECRET = "89d41a45fd652ff205b550ca8dfd07e1"
APP_ID = "53322784fb6c43a19a4f50662ecb852f"
APPLICATION_HEADER = "a7a84fc90707952b42d7434b9ab78007"
MD5_KEY = "#q&8UT6eRV79ol4*"

# CS106 product identifiers.
SUPPORTED_PRODUCT_ID = 10
SUPPORTED_MODEL_ID = 36


class HomerunPetApi:
    """Communicate with the HomerunPET cloud API."""

    def __init__(
        self,
        session: ClientSession,
        email: str,
        password: str,
        login_device_id: str | None = None,
        client_device_id: str | None = None,
        device_serial: str | None = None,
    ):
        self.session = session
        self.email = email
        self.password = password
        self.login_device_id = login_device_id or str(uuid.uuid4())
        self.client_device_id = client_device_id or str(uuid.uuid4())
        self.device_serial = device_serial
        self.token = None

    @staticmethod
    def transform_password(password: str) -> str:
        """Transform the account password for authentication."""
        raw = f"{APP_KEY}{password}{MD5_KEY}"
        return hashlib.md5(raw.encode("utf-8")).hexdigest()[7:27]

    @staticmethod
    def generate_timestamp() -> str:
        """Generate the API request timestamp."""
        return str(int(time.time()))

    @staticmethod
    def sign_request(params: dict, timestamp: str) -> str:
        """Generate the HomerunPET API request signature."""
        parts = "".join(
            f"{key}={params[key]}&"
            for key in sorted(params.keys(), reverse=True)
        )
        raw = f"{parts}appKey={APP_SECRET}&timestamp={timestamp}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _headers(self, timestamp: str, authenticated: bool = False) -> dict:
        """Build HTTP request headers."""
        headers = {
            "Content-Type": "application/json; charset=UTF-8",
            "X-Application-Id": APPLICATION_HEADER,
            "X-Client-Platform": "Android",
            "X-Client-Device-Model": "Home Assistant",
            "X-Client-Device-Id": self.client_device_id,
            "X-Client-App-Version": "3.6.13",
            "X-Client-OS-Version": "17",
            "X-Client-Device-Brand": "Home Assistant",
            "X-Client-Time-Zone": "America/New_York",
            "X-Sign-Timestamp": timestamp,
            "Accept-Language": "EN",
            "x-lang": "EN",
        }

        if authenticated:
            if not self.token:
                raise RuntimeError("Not logged in.")

            headers["x-token"] = self.token

        return headers

    async def _post(
        self,
        endpoint: str,
        params: dict,
        authenticated: bool = False,
    ) -> dict:
        """Send a signed POST request."""
        timestamp = self.generate_timestamp()

        payload = {
            "data": params,
            "timestamp": timestamp,
            "sign": self.sign_request(params, timestamp),
        }

        timeout = ClientTimeout(total=30)

        async with self.session.post(
            f"{API_BASE}{endpoint}",
            json=payload,
            headers=self._headers(timestamp, authenticated),
            timeout=timeout,
        ) as response:
            response.raise_for_status()
            result = await response.json()

        if str(result.get("code")) != "200":
            raise RuntimeError(
                result.get("msg") or "HomerunPET API request failed."
            )

        return result

    async def login(self):
        """Authenticate with the HomerunPET cloud."""
        params = {
            "password": self.transform_password(self.password),
            "countryCode": "USA",
            "appId": APP_ID,
            "model": "Home Assistant",
            "langType": "EN",
            "region": "America",
            "deviceId": self.login_device_id,
            "email": self.email,
        }

        result = await self._post(
            "/app/v1/login/emailPassword",
            params,
        )

        self.token = result["data"]["token"]
        return True

    async def authenticated_post(self, endpoint: str, params: dict):
        """Send an authenticated POST request."""
        if not self.token:
            await self.login()

        return await self._post(
            endpoint,
            params,
            authenticated=True,
        )

    async def get_families(self) -> list[dict]:
        """Retrieve families associated with the authenticated account."""
        result = await self.authenticated_post(
            "/app/v1/family/list",
            {
                "limit": 100,
                "page": 1,
            },
        )

        data = result.get("data") or {}
        return data.get("list") or []

    async def get_devices(self, family_id: int) -> list[dict]:
        """Retrieve devices belonging to a family."""
        result = await self.authenticated_post(
            "/app/v1/devices/list",
            {
                "familyId": family_id,
                "limit": 30,
                "page": 1,
            },
        )

        data = result.get("data") or {}
        return data.get("list") or []

    @staticmethod
    def is_supported_device(device: dict) -> bool:
        """Return whether a device is a supported CS106 litter box."""
        try:
            return (
                int(device.get("devicesProductId", 0))
                == SUPPORTED_PRODUCT_ID
                and int(device.get("devicesModelId", 0))
                == SUPPORTED_MODEL_ID
            )
        except (TypeError, ValueError):
            return False

    def _require_device(self):
        """Ensure a device has been selected."""
        if not self.device_serial:
            raise RuntimeError("No HomerunPET device has been selected.")

    async def device_control(self, inner_headers, method, body, url):
        """Send a device control request through the cloud API."""
        self._require_device()

        params = {
            "headers": json.dumps(
                inner_headers,
                separators=(",", ":"),
            ),
            "method": method,
            "body": body,
            "url": url,
        }

        return await self.authenticated_post(
            "/app/v1/devices/control",
            params,
        )

    async def get_litter_margin(self):
        """Retrieve litter supply and waste-bin status."""
        self._require_device()

        inner_headers = {
            "deviceSerial": self.device_serial,
            "domainIdentifier": "customDomain",
            "localIndex": 0,
            "propIdentifier": "LitterMargin",
            "resourceCategory": "global",
            "Content-Type": "application/json",
        }

        result = await self.device_control(
            inner_headers,
            "GET",
            "{}",
            "/api/v3/device/otap/prop",
        )

        return result["data"]["data"]

    async def get_exceptions(self):
        """Retrieve device exception status."""
        self._require_device()

        result = await self.authenticated_post(
            "/app/v1/devicesExceptionStatus/list",
            {"deviceSerial": self.device_serial},
        )

        data = result.get("data") or {}
        return data.get("list") or []

    async def clean(self):
        """Start manual cleaning."""
        self._require_device()

        inner_headers = {
            "deviceSerial": self.device_serial,
            "domainIdentifier": "customDomain",
            "localIndex": 0,
            "actionIdentifier": "ManualShovel",
            "resourceCategory": "global",
            "Content-Type": "application/json",
        }

        return await self.device_control(
            inner_headers,
            "PUT",
            '{"value":null}',
            "/api/v3/device/otap/action",
        )

    async def fill(self, portions: int = 1):
        """Dispense litter in the requested number of portions."""
        self._require_device()

        if portions not in (1, 2, 3):
            raise ValueError("Fill portions must be 1, 2, or 3.")

        inner_headers = {
            "deviceSerial": self.device_serial,
            "domainIdentifier": "customDomain",
            "localIndex": 0,
            "actionIdentifier": "AutomaticSand",
            "resourceCategory": "global",
            "Content-Type": "application/json",
        }

        return await self.device_control(
            inner_headers,
            "PUT",
            str(portions),
            "/api/v3/device/otap/action",
        )
