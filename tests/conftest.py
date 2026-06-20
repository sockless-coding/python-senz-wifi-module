"""Shared test fixtures."""

import pytest

# Sample API response data for testing
SAMPLE_AUTH_RESPONSE = {
    "SessionId": "test-session-id-12345",
    "NewAccount": False,
    "ErrorCode": 0,
    "RoleType": 1,
    "Email": "test@example.com",
    "Language": "en",
}

SAMPLE_THERMOSTAT_DATA = {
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
                        },
                        {
                            "ScheduleType": 2,
                            "Clock": "22:00",
                            "TempFloor": 1800,
                            "Active": True,
                        },
                    ],
                }
            ],
        }
    ],
}

SAMPLE_THERMOSTATS_RESPONSE = {
    "Groups": [
        {
            "GroupName": "Ground Floor",
            "GroupId": 1,
            "GroupColor": "#FF0000",
            "Thermostats": [SAMPLE_THERMOSTAT_DATA],
        }
    ]
}

SAMPLE_UPDATE_RESPONSE = {
    "Success": True,
}

SAMPLE_NOTIFICATION_DATA = {
    "SequenceNr": 1,
    "Action": "TemperatureChange",
    "Thermostat": SAMPLE_THERMOSTAT_DATA,
}


@pytest.fixture
def auth_response_data():
    return SAMPLE_AUTH_RESPONSE


@pytest.fixture
def thermostat_data():
    return SAMPLE_THERMOSTAT_DATA


@pytest.fixture
def thermostats_response_data():
    return SAMPLE_THERMOSTATS_RESPONSE


@pytest.fixture
def update_response_data():
    return SAMPLE_UPDATE_RESPONSE


@pytest.fixture
def notification_data():
    return SAMPLE_NOTIFICATION_DATA
