
"""Python library for interacting with SenzWifi (Pentair Thermal WiFi) API."""

from .client import AsyncSenzWifi
from .exceptions import (
    APIError,
    AuthenticationError,
    DeviceNotFoundError,
    SenzWifiError,
    SessionExpiredError,
)
from .models import (
    AuthResponse,
    Day,
    Event,
    Group,
    Notification,
    RegulationMode,
    Schedule,
    Thermostat,
    ThermostatsResponse,
    UpdateThermostatResponse,
    celsius_to_temp,
    temp_to_celsius,
)

__version__ = "0.1.0"

__all__ = [
    # Client
    "AsyncSenzWifi",
    # Exceptions
    "SenzWifiError",
    "AuthenticationError",
    "SessionExpiredError",
    "DeviceNotFoundError",
    "APIError",
    # Models
    "AuthResponse",
    "Thermostat",
    "Group",
    "ThermostatsResponse",
    "UpdateThermostatResponse",
    "Notification",
    "Schedule",
    "Day",
    "Event",
    "RegulationMode",
    # Utilities
    "temp_to_celsius",
    "celsius_to_temp",
    # Version
    "__version__",
]
