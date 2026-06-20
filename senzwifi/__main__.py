"""CLI entry point for SenzWifi."""

from __future__ import annotations

import argparse
import asyncio
import sys

from .client import AsyncSenzWifi
from .exceptions import DeviceNotFoundError, SenzWifiError
from .models import RegulationMode


async def run(args: argparse.Namespace) -> None:
    """Run the CLI command."""
    async with AsyncSenzWifi(args.username, args.password) as client:
        await client.authenticate()

        if args.command == "list":
            await _cmd_list(client)
        elif args.command == "get":
            await _cmd_get(client, args.device)
        elif args.command == "set":
            await _cmd_set(client, args.device, args.temperature)
        elif args.command == "off":
            await _cmd_off(client, args.device)
        elif args.command == "boost":
            await _cmd_boost(client, args.device)
        else:
            print("No command specified. Use --help for usage.", file=sys.stderr)
            sys.exit(1)


async def _cmd_list(client: AsyncSenzWifi) -> None:
    """List all devices."""
    response = await client.get_thermostats()
    thermostats = response.get_all_thermostats()

    print(f"Found {len(thermostats)} device(s) across {len(response.groups)} group(s)")
    print()

    for group in response.groups:
        print(f"Group: {group.group_name} (ID: {group.group_id})")
        for t in group.thermostats:
            mode = (
                RegulationMode(t.regulation_mode).name
                if t.regulation_mode in RegulationMode
                else str(t.regulation_mode)
            )
            print(f"  [{t.serial_number}] {t.room}")
            print(f"    Temperature: {t.temperature_celsius:.1f}°C")
            print(f"    Mode: {mode}")
            print(f"    Online: {t.online}")
            print(f"    Heating: {t.heating}")
            print()


async def _cmd_get(client: AsyncSenzWifi, device_serial: str) -> None:
    """Get device status."""
    try:
        t = await client.get_thermostat(device_serial)
        mode = (
            RegulationMode(t.regulation_mode).name
            if t.regulation_mode in RegulationMode
            else str(t.regulation_mode)
        )
        print(f"Device: {t.room} ({t.serial_number})")
        print(f"  Group: {t.group_name}")
        print(f"  Temperature: {t.temperature_celsius:.1f}°C")
        print(f"  Mode: {mode}")
        print(f"  Online: {t.online}")
        print(f"  Heating: {t.heating}")
        print(f"  Manual Temperature: {t.manual_temperature_celsius:.1f}°C")
        print(f"  Comfort Temperature: {t.comfort_temperature_celsius:.1f}°C")
        print(f"  Min Temperature: {t.min_temp_celsius:.1f}°C")
        print(f"  Max Temperature: {t.max_temp_celsius:.1f}°C")
        print(f"  Frost Temperature: {t.frost_temperature_celsius:.1f}°C")
        print(f"  Vacation Enabled: {t.vacation_enabled}")
        print(f"  Selected Schedule: {t.selected_schedule}")
        print(f"  SW Version: {t.sw_version}")
    except DeviceNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


async def _cmd_set(client: AsyncSenzWifi, device_serial: str, temperature: float) -> None:
    """Set manual temperature."""
    try:
        result = await client.set_manual_temperature(device_serial, temperature)
        if result.success:
            print(f"Set {device_serial} to {temperature:.1f}°C (manual mode)")
        else:
            print(f"Failed to set temperature for {device_serial}", file=sys.stderr)
            sys.exit(1)
    except DeviceNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


async def _cmd_off(client: AsyncSenzWifi, device_serial: str) -> None:
    """Turn off a device."""
    try:
        result = await client.turn_off(device_serial)
        if result.success:
            print(f"Turned off {device_serial}")
        else:
            print(f"Failed to turn off {device_serial}", file=sys.stderr)
            sys.exit(1)
    except DeviceNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


async def _cmd_boost(client: AsyncSenzWifi, device_serial: str) -> None:
    """Start boost mode."""
    try:
        result = await client.start_boost(device_serial)
        if result.success:
            print(f"Started boost on {device_serial} (3 hours)")
        else:
            print(f"Failed to start boost on {device_serial}", file=sys.stderr)
            sys.exit(1)
    except DeviceNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Control SenzWifi thermostats"
    )
    parser.add_argument("--username", required=True, help="Username/email for SenzWifi")
    parser.add_argument("--password", required=True, help="Password for SenzWifi")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    subparsers.add_parser("list", help="List all devices")

    get_parser = subparsers.add_parser("get", help="Get device status")
    get_parser.add_argument("device", help="Device serial number")

    set_parser = subparsers.add_parser("set", help="Set manual temperature")
    set_parser.add_argument("device", help="Device serial number")
    set_parser.add_argument("temperature", type=float, help="Temperature in Celsius")

    off_parser = subparsers.add_parser("off", help="Turn off a device")
    off_parser.add_argument("device", help="Device serial number")

    boost_parser = subparsers.add_parser("boost", help="Start boost mode (3 hours)")
    boost_parser.add_argument("device", help="Device serial number")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        asyncio.run(run(args))
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        sys.exit(130)
    except SenzWifiError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
