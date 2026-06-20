"""Tests for SenzWifi data models."""

from senzwifi.models import (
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


class TestTemperatureConversion:
    def test_temp_to_celsius(self):
        assert temp_to_celsius(2100) == 21.0
        assert temp_to_celsius(1800) == 18.0
        assert temp_to_celsius(500) == 5.0
        assert temp_to_celsius(0) == 0.0

    def test_celsius_to_temp(self):
        assert celsius_to_temp(21.0) == 2100
        assert celsius_to_temp(18.0) == 1800
        assert celsius_to_temp(5.0) == 500
        assert celsius_to_temp(0.0) == 0

    def test_round_trip(self):
        for celsius in [5.0, 18.0, 21.0, 25.5, 35.0]:
            raw = celsius_to_temp(celsius)
            assert temp_to_celsius(raw) == celsius


class TestRegulationMode:
    def test_regulation_mode_values(self):
        assert RegulationMode.SCHEDULE == 1
        assert RegulationMode.BOOST == 2
        assert RegulationMode.MANUAL == 3
        assert RegulationMode.OFF == 5

    def test_regulation_mode_from_int(self):
        assert RegulationMode(1) == RegulationMode.SCHEDULE
        assert RegulationMode(2) == RegulationMode.BOOST
        assert RegulationMode(3) == RegulationMode.MANUAL
        assert RegulationMode(5) == RegulationMode.OFF


class TestAuthResponse:
    def test_from_dict(self, auth_response_data):
        result = AuthResponse.from_dict(auth_response_data)
        assert result.session_id == "test-session-id-12345"
        assert result.email == "test@example.com"
        assert result.error_code == 0
        assert result.is_success is True

    def test_is_success_with_error(self):
        data = {
            "SessionId": "",
            "NewAccount": False,
            "ErrorCode": 1,
            "RoleType": 0,
            "Email": "test@example.com",
            "Language": "en",
        }
        result = AuthResponse.from_dict(data)
        assert result.is_success is False


class TestEvent:
    def test_from_dict(self):
        data = {
            "ScheduleType": 1,
            "Clock": "06:00",
            "TempFloor": 2100,
            "Active": True,
        }
        event = Event.from_dict(data)
        assert event.schedule_type == 1
        assert event.clock == "06:00"
        assert event.temp_floor == 2100
        assert event.active is True
        assert event.temp_floor_celsius == 21.0

    def test_to_dict(self):
        event = Event(schedule_type=1, clock="06:00", temp_floor=2100, active=True)
        result = event.to_dict()
        assert result == {
            "ScheduleType": 1,
            "Clock": "06:00",
            "TempFloor": 2100,
            "Active": True,
        }


class TestDay:
    def test_from_dict(self):
        data = {
            "WeekDayGrpNo": 1,
            "IsDefined": True,
            "Events": [
                {"ScheduleType": 1, "Clock": "06:00", "TempFloor": 2100, "Active": True},
            ],
        }
        day = Day.from_dict(data)
        assert day.week_day_grp_no == 1
        assert day.is_defined is True
        assert len(day.events) == 1
        assert day.events[0].clock == "06:00"

    def test_to_dict(self):
        event = Event(schedule_type=1, clock="06:00", temp_floor=2100, active=True)
        day = Day(week_day_grp_no=1, is_defined=True, events=[event])
        result = day.to_dict()
        assert result["WeekDayGrpNo"] == 1
        assert result["IsDefined"] is True
        assert len(result["Events"]) == 1


class TestSchedule:
    def test_from_dict(self):
        data = {
            "Number": 1,
            "Name": "Standard",
            "Days": [
                {
                    "WeekDayGrpNo": 1,
                    "IsDefined": True,
                    "Events": [
                        {"ScheduleType": 1, "Clock": "06:00", "TempFloor": 2100, "Active": True},
                    ],
                }
            ],
        }
        schedule = Schedule.from_dict(data)
        assert schedule.number == 1
        assert schedule.name == "Standard"
        assert len(schedule.days) == 1

    def test_to_dict(self):
        event = Event(schedule_type=1, clock="06:00", temp_floor=2100, active=True)
        day = Day(week_day_grp_no=1, is_defined=True, events=[event])
        schedule = Schedule(number=1, name="Standard", days=[day])
        result = schedule.to_dict()
        assert result["Number"] == 1
        assert result["Name"] == "Standard"
        assert len(result["Days"]) == 1


class TestThermostat:
    def test_from_dict(self, thermostat_data):
        t = Thermostat.from_dict(thermostat_data)
        assert t.serial_number == "SN123456789"
        assert t.room == "Living Room"
        assert t.temperature == 2100
        assert t.temperature_celsius == 21.0
        assert t.regulation_mode == 1
        assert t.online is True
        assert t.heating is False
        assert t.manual_temperature_celsius == 21.0
        assert t.comfort_temperature_celsius == 22.0
        assert t.max_temp_celsius == 35.0
        assert t.min_temp_celsius == 5.0
        assert t.frost_temperature_celsius == 5.0
        assert len(t.schedules) == 1
        assert t.schedules[0].name == "Standard"

    def test_to_dict(self, thermostat_data):
        t = Thermostat.from_dict(thermostat_data)
        result = t.to_dict()
        assert result["Room"] == "Living Room"
        assert result["RegulationMode"] == 1
        assert result["ManualTemperature"] == 2100
        assert result["VacationEnabled"] == 0

    def test_to_dict_vacation_enabled(self, thermostat_data):
        thermostat_data["VacationEnabled"] = True
        t = Thermostat.from_dict(thermostat_data)
        result = t.to_dict()
        assert result["VacationEnabled"] == 1


class TestGroup:
    def test_from_dict(self):
        data = {
            "GroupName": "Ground Floor",
            "GroupId": 1,
            "GroupColor": "#FF0000",
            "Thermostats": [],
        }
        group = Group.from_dict(data)
        assert group.group_name == "Ground Floor"
        assert group.group_id == 1
        assert group.group_color == "#FF0000"
        assert group.thermostats == []


class TestThermostatsResponse:
    def test_from_dict(self, thermostats_response_data):
        result = ThermostatsResponse.from_dict(thermostats_response_data)
        assert len(result.groups) == 1
        assert result.groups[0].group_name == "Ground Floor"

    def test_get_all_thermostats(self, thermostats_response_data):
        result = ThermostatsResponse.from_dict(thermostats_response_data)
        thermostats = result.get_all_thermostats()
        assert len(thermostats) == 1
        assert thermostats[0].serial_number == "SN123456789"

    def test_get_thermostat_found(self, thermostats_response_data):
        result = ThermostatsResponse.from_dict(thermostats_response_data)
        t = result.get_thermostat("SN123456789")
        assert t is not None
        assert t.room == "Living Room"

    def test_get_thermostat_not_found(self, thermostats_response_data):
        result = ThermostatsResponse.from_dict(thermostats_response_data)
        t = result.get_thermostat("NONEXISTENT")
        assert t is None


class TestUpdateThermostatResponse:
    def test_from_dict_success(self):
        data = {"Success": True}
        result = UpdateThermostatResponse.from_dict(data)
        assert result.success is True

    def test_from_dict_failure(self):
        data = {"Success": False}
        result = UpdateThermostatResponse.from_dict(data)
        assert result.success is False


class TestNotification:
    def test_from_dict(self, notification_data):
        result = Notification.from_dict(notification_data)
        assert result.sequence_nr == 1
        assert result.action == "TemperatureChange"
        assert result.thermostat.serial_number == "SN123456789"
        assert result.thermostat.room == "Living Room"
