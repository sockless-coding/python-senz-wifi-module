"""Tests for SenzWifi async client."""

from datetime import datetime, timedelta, timezone

import pytest
import respx
from httpx import Response

from senzwifi import AsyncSenzWifi
from senzwifi.constants import BASE_URL
from senzwifi.exceptions import (
    APIError,
    AuthenticationError,
    DeviceNotFoundError,
)
from senzwifi.models import RegulationMode


@pytest.fixture
def client():
    return AsyncSenzWifi("test@example.com", "password123")


@pytest.fixture(autouse=True)
def router():
    """Enable respx mocking for all tests in this module."""
    with respx.mock:
        respx.route(method="GET", url=f"{BASE_URL}/authenticate").mock(
            return_value=Response(200, json={
                "SessionId": "test-session-id-12345",
                "NewAccount": False,
                "ErrorCode": 0,
                "RoleType": 1,
                "Email": "test@example.com",
                "Language": "en",
            })
        )
        respx.route(method="GET", url=f"{BASE_URL}/thermostats").mock(
            return_value=Response(200, json={
                "Groups": [
                    {
                        "GroupName": "Ground Floor",
                        "GroupId": 1,
                        "GroupColor": "#FF0000",
                        "Thermostats": [
                            {
                                "SerialNumber": "SN123456789",
                                "Room": "Living Room",
                                "IconId": 1,
                                "GroupName": "Ground Floor",
                                "GroupId": 1,
                                "Temperature": 2100,
                                "RegulationMode": 1,
                                "VacationEnabled": False,
                                "VacationBeginDay": "",
                                "VacationEndDay": "",
                                "VacationTemperature": 1000,
                                "ComfortTemperature": 2200,
                                "ComfortEndTime": "",
                                "ComfortOverride": 0,
                                "ManualTemperature": 2100,
                                "LastPrimaryModeIsAuto": True,
                                "FrostTemperature": 500,
                                "FrostProtectionIsEnabled": False,
                                "FirstWarmingDaysleft": 0,
                                "BoostDuration": 180,
                                "BoostFloorTemp": 2800,
                                "BoostRoomTemp": 2500,
                                "SensorApplication": 0,
                                "NoSensorPwmIndex": 0,
                                "Online": True,
                                "Heating": False,
                                "EarlyStartOfHeating": False,
                                "MaxTemp": 3500,
                                "MinTemp": 500,
                                "ErrorCode": 0,
                                "Confirmed": True,
                                "Email": "test@example.com",
                                "UTCOffsetSec": 3600,
                                "Assigned": True,
                                "SWVersion": "1.0.0",
                                "HasBeenAssigned": True,
                                "SelectedSchedule": 1,
                                "Schedules": [
                                    {
                                        "Number": 1,
                                        "Name": "Standard",
                                        "Days": [
                                            {
                                                "WeekDayGrpNo": 1,
                                                "IsDefined": True,
                                                "Events": [
                                                    {
                                                        "ScheduleType": 1,
                                                        "Clock": "06:00",
                                                        "TempFloor": 2100,
                                                        "Active": True,
                                                    }
                                                ],
                                            }
                                        ],
                                    }
                                ],
                            }
                        ],
                    }
                ]
            })
        )
        respx.route(method="POST", url=f"{BASE_URL}/thermostat").mock(
            return_value=Response(200, json={"Success": True})
        )
        yield


@pytest.mark.asyncio
class TestAuthenticate:
    async def test_authenticate_success(self, client):
        result = await client.authenticate()
        assert result.session_id == "test-session-id-12345"
        assert result.is_success is True
        assert client._session_id == "test-session-id-12345"

    async def test_authenticate_failure(self, client):
        respx.route(method="GET", url=f"{BASE_URL}/authenticate").mock(
            return_value=Response(200, json={
                "SessionId": "",
                "NewAccount": False,
                "ErrorCode": 1,
                "RoleType": 0,
                "Email": "test@example.com",
                "Language": "en",
            })
        )
        with pytest.raises(AuthenticationError, match="error code"):
            await client.authenticate()

    async def test_authenticate_http_error(self, client):
        respx.route(method="GET", url=f"{BASE_URL}/authenticate").mock(
            return_value=Response(500, text="Internal Server Error")
        )
        with pytest.raises(APIError):
            await client.authenticate()


@pytest.mark.asyncio
class TestGetThermostats:
    async def test_get_thermostats(self, client):
        await client.authenticate()
        result = await client.get_thermostats()
        assert len(result.groups) == 1
        assert result.groups[0].group_name == "Ground Floor"
        thermostats = result.get_all_thermostats()
        assert len(thermostats) == 1
        assert thermostats[0].serial_number == "SN123456789"

    async def test_get_thermostats_auto_auth(self, client):
        result = await client.get_thermostats()
        assert len(result.groups) == 1
        assert client._session_id == "test-session-id-12345"

    async def test_get_thermostats_session_expired_reauth(self, client):
        # Override thermostats to return 401 first, then 200
        respx.route(method="GET", url=f"{BASE_URL}/thermostats").mock(
            return_value=Response(401, text="Unauthorized")
        )
        respx.route(method="GET", url=f"{BASE_URL}/thermostats").mock(
            return_value=Response(200, json={
                "Groups": [
                    {
                        "GroupName": "Ground Floor",
                        "GroupId": 1,
                        "GroupColor": "#FF0000",
                        "Thermostats": [],
                    }
                ]
            })
        )

        await client.authenticate()
        result = await client.get_thermostats()
        assert len(result.groups) == 1


@pytest.mark.asyncio
class TestGetThermostat:
    async def test_get_thermostat_found(self, client):
        await client.authenticate()
        t = await client.get_thermostat("SN123456789")
        assert t.serial_number == "SN123456789"
        assert t.room == "Living Room"

    async def test_get_thermostat_not_found(self, client):
        await client.authenticate()
        with pytest.raises(DeviceNotFoundError, match="not found"):
            await client.get_thermostat("NONEXISTENT")


@pytest.mark.asyncio
class TestUpdateThermostat:
    async def test_set_manual_temperature(self, client):
        await client.authenticate()
        result = await client.set_manual_temperature("SN123456789", 22.5)
        assert result.success is True

    async def test_turn_off(self, client):
        await client.authenticate()
        result = await client.turn_off("SN123456789")
        assert result.success is True

    async def test_start_boost(self, client):
        await client.authenticate()
        result = await client.start_boost("SN123456789")
        assert result.success is True

    async def test_start_boost_with_end_time(self, client):
        await client.authenticate()
        end_time = datetime.now(timezone.utc) + timedelta(hours=1)
        result = await client.start_boost("SN123456789", end_time=end_time)
        assert result.success is True

    async def test_update_thermostat_session_expired_reauth(self, client):
        # Override thermostat POST to return 401 first, then 200
        respx.route(method="POST", url=f"{BASE_URL}/thermostat").mock(
            return_value=Response(401, text="Unauthorized")
        )
        respx.route(method="POST", url=f"{BASE_URL}/thermostat").mock(
            return_value=Response(200, json={"Success": True})
        )

        await client.authenticate()
        t = await client.get_thermostat("SN123456789")
        t.regulation_mode = RegulationMode.MANUAL
        result = await client.update_thermostat("SN123456789", t)
        assert result.success is True


@pytest.mark.asyncio
class TestRetry:
    async def test_retry_on_500_then_success(self, client):
        # Override authenticate to return 500 twice, then success
        respx.route(method="GET", url=f"{BASE_URL}/authenticate").mock(
            return_value=Response(500, text="Error")
        )
        respx.route(method="GET", url=f"{BASE_URL}/authenticate").mock(
            return_value=Response(500, text="Error")
        )
        respx.route(method="GET", url=f"{BASE_URL}/authenticate").mock(
            return_value=Response(200, json={
                "SessionId": "test-session-id-12345",
                "NewAccount": False,
                "ErrorCode": 0,
                "RoleType": 1,
                "Email": "test@example.com",
                "Language": "en",
            })
        )

        result = await client.authenticate()
        assert result.is_success is True

    async def test_retry_exhausted(self, client):
        respx.route(method="GET", url=f"{BASE_URL}/authenticate").mock(
            return_value=Response(500, text="Error")
        )
        with pytest.raises(APIError, match="3 attempts"):
            await client.authenticate()


@pytest.mark.asyncio
class TestContextManager:
    async def test_async_context_manager(self):
        async with AsyncSenzWifi("test@example.com", "password123") as client:
            result = await client.authenticate()
            assert result.is_success is True
            assert client._client is not None
