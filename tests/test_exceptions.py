"""Tests for SenzWifi exceptions."""

import pytest

from senzwifi.exceptions import (
    APIError,
    AuthenticationError,
    DeviceNotFoundError,
    SenzWifiError,
    SessionExpiredError,
)


class TestExceptionHierarchy:
    def test_base_exception(self):
        assert issubclass(AuthenticationError, SenzWifiError)
        assert issubclass(SessionExpiredError, SenzWifiError)
        assert issubclass(DeviceNotFoundError, SenzWifiError)
        assert issubclass(APIError, SenzWifiError)

    def test_all_inherit_from_base(self):
        for exc_class in [AuthenticationError, SessionExpiredError, DeviceNotFoundError, APIError]:
            exc = exc_class("test message")
            assert isinstance(exc, SenzWifiError)
            assert isinstance(exc, Exception)

    def test_exception_messages(self):
        exc = AuthenticationError("auth failed")
        assert str(exc) == "auth failed"

        exc = SessionExpiredError("session expired")
        assert str(exc) == "session expired"

        exc = DeviceNotFoundError("device not found")
        assert str(exc) == "device not found"

        exc = APIError("api error")
        assert str(exc) == "api error"

    def test_catch_base_exception(self):
        with pytest.raises(SenzWifiError):
            raise AuthenticationError("test")

        with pytest.raises(SenzWifiError):
            raise SessionExpiredError("test")

        with pytest.raises(SenzWifiError):
            raise DeviceNotFoundError("test")

        with pytest.raises(SenzWifiError):
            raise APIError("test")
