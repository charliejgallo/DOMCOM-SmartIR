"""Validate device JSON files and, with --docs, list them in docs/.

Usage:
    python3 test_device_data.py codes/*/*.json
    python3 test_device_data.py --docs codes/*/*.json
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


async def test_json(file_path, docs):
    """Validate one device file and add it to the listing."""
    p = pathlib.Path(file_path)
    path = p.parts
    if path[0] != "codes" and path[0] != "custom_codes":
        return True
    file_name = path[-1]
    device_class = path[-2]
    if device_data := DeviceData.read_file_as_json(file_path):
        if await DeviceData.check_file(
            file_name,
            device_data,
            device_class,
            CHECK_DATA[device_class],
        ):
            docs[device_class].append(
                {
                    "file": file_name,
                    "manufacturer": device_data["manufacturer"],
                    "models": ", ".join(device_data["supportedModels"]),
                    "controller": device_data["supportedController"],
                }
            )
            return True
    return False


def write_docs(device_class, rows):
    """Rewrite the table of a docs/*_CODES.md file, keeping its introduction."""
    path = pathlib.Path("docs") / f"{device_class.upper()}_CODES.md"
    intro = path.read_text(encoding="utf-8").split("<!-- MARKDOWN")[0]
    intro = intro.split("| File |")[0].rstrip()
    lines = [
        "| File | Manufacturer | Models | Controller |",
        "| ---- | ------------ | ------ | ---------- |",
    ]
    for row in rows:
        cells = (row["file"], row["manufacturer"], row["models"], row["controller"])
        lines.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
    path.write_text(intro + "\n\n" + "\n".join(lines) + "\n", encoding="utf-8")


async def main():
    """Validate the files given on the command line."""
    exit = 0
    generate_docs = False
    docs = {"climate": [], "fan": [], "media_player": [], "light": []}

    files = sys.argv
    files.pop(0)
    if not len(files):
        sys.exit(0)
    if files[0] == "--docs":
        files.pop(0)
        generate_docs = True

    if len(files):
        for file_path in files:
            if not await test_json(file_path, docs):
                exit = 1

        if generate_docs:
            for device_class in docs.keys():
                write_docs(device_class, docs[device_class])

    sys.exit(exit)


asyncio.run(main())
