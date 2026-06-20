"""Exceptions for SenzWifi API."""


class SenzWifiError(Exception):
    """Base exception for all SenzWifi errors."""


class AuthenticationError(SenzWifiError):
    """Raised when authentication fails."""


class SessionExpiredError(SenzWifiError):
    """Raised when session has expired and needs to be refreshed."""


class DeviceNotFoundError(SenzWifiError):
    """Raised when a device with the given serial number is not found."""


class APIError(SenzWifiError):
    """Raised when API returns an error response."""
