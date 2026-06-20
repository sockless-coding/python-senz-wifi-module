"""Monitor thermostat changes in real time.

This example connects to the SenzWifi API and watches for any thermostat
state changes using long-polling notifications.

Usage:
    python -m examples.monitor --username "your@email.com" --password "your-password"
"""

from __future__ import annotations

import argparse
import asyncio
import sys

from senzwifi import AsyncSenzWifi, RegulationMode


async def monitor(
    email: str,
    password: str,
    poll_timeout: float = 300.0,
) -> None:
    """Monitor thermostat changes in real time."""
    async with AsyncSenzWifi(email, password) as client:
        await client.authenticate()

        # Show initial state
        response = await client.get_thermostats()
        thermostats = response.get_all_thermostats()

        print(f"Monitoring {len(thermostats)} thermostat(s) across {len(response.groups)} group(s)")
        print("-" * 60)

        for t in thermostats:
            mode = (
                RegulationMode(t.regulation_mode).name
                if t.regulation_mode in RegulationMode
                else str(t.regulation_mode)
            )
            status = "ON" if t.heating else "OFF"
            print(
                f"[INIT] {t.room} ({t.serial_number}): "
                f"{t.temperature_celsius:.1f}°C, mode={mode}, heating={status}"
            )

        print("-" * 60)
        print("Waiting for changes (Ctrl+C to stop)...\n")

        # Watch for changes
        try:
            while True:
                notification = await client.wait_for_notification(timeout=poll_timeout)
                if notification:
                    t = notification.thermostat
                    mode = (
                        RegulationMode(t.regulation_mode).name
                        if t.regulation_mode in RegulationMode
                        else str(t.regulation_mode)
                    )
                    status = "ON" if t.heating else "OFF"
                    print(
                        f"[CHANGE] {t.room} ({t.serial_number}): "
                        f"{t.temperature_celsius:.1f}°C, mode={mode}, heating={status} "
                        f"(action={notification.action})"
                    )
                else:
                    print("[TIMEOUT] No changes detected, polling again...")
        except KeyboardInterrupt:
            print("\nStopped monitoring.")


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Monitor SenzWifi thermostat changes")
    parser.add_argument("--username", required=True, help="Account email")
    parser.add_argument("--password", required=True, help="Account password")
    parser.add_argument(
        "--timeout",
        type=float,
        default=300.0,
        help="Poll timeout in seconds (default: 300)",
    )
    args = parser.parse_args()

    try:
        asyncio.run(monitor(args.username, args.password, args.timeout))
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
