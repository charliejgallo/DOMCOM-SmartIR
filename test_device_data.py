"""Validate device JSON files.

Usage:
    python3 test_device_data.py codes/*/*.json

The type of a file is the name of the folder it is in. What is wrong with a
file is written to the error output, and the exit status is 1.
"""

import asyncio
import pathlib
import sys

from custom_components.smartir.device_data import DeviceData

CHECK_DATA = {
    "climate": {
        "hvac_modes": ["auto", "heat", "cool", "heat_cool", "fan_only", "dry"],
    },
    "fan": {},
    "media_player": {},
    "light": {},
}


async def valid(file_path) -> bool:
    """Validate one device file."""
    path = pathlib.Path(file_path)
    device_class = path.parent.name
    if device_class not in CHECK_DATA:
        print(
            f"{file_path}: not in a folder named after a type ({', '.join(CHECK_DATA)})",
            file=sys.stderr,
        )
        return False
    device_data = DeviceData.read_file_as_json(file_path)
    return bool(device_data) and bool(
        await DeviceData.check_file(
            path.name, device_data, device_class, dict(CHECK_DATA[device_class])
        )
    )


async def main():
    """Validate the files given on the command line."""
    results = [await valid(file_path) for file_path in sys.argv[1:]]
    sys.exit(0 if all(results) else 1)


asyncio.run(main())
