"""Access to the device files: the library and the user's own codes."""

from dataclasses import dataclass
import json
import logging
from pathlib import Path

from .device_data import DeviceData

_LOGGER = logging.getLogger(__name__)

BASE = Path(__file__).absolute().parent
CUSTOM = "custom_codes"
# The first folder wins when both hold the same code.
FOLDERS = (CUSTOM, "codes")
# Brands that some files write in another way. The files keep it, because the
# sync with the original projects compares it.
BRANDS = {
    "Dalkin": "Daikin",
    "FUJITSU": "Fujitsu",
    "Ggeneral Electric": "General Electric",
    "Grunding": "Grundig",
    "Hyndai": "Hyundai",
    "SHARP": "Sharp",
    "Senville (F-native, RG66A2/BGEFU1)": "Senville",
}


def brand(manufacturer: str) -> str:
    """Return the name of a manufacturer as it is shown."""
    name = str(manufacturer).strip()
    return BRANDS.get(name, name)


@dataclass(frozen=True)
class DeviceFile:
    """What the interface shows of a device file."""

    code: str
    manufacturer: str
    models: tuple[str, ...]
    custom: bool

    @property
    def label(self) -> str:
        """Return the text shown in the list of codes."""
        text = f"{self.code} · {', '.join(self.models)}"
        return f"{text} ({CUSTOM})" if self.custom else text


def read_device(device_type: str, code) -> tuple[Path | None, dict | None]:
    """Return the path and the content of a device file."""
    (BASE / CUSTOM / device_type).mkdir(parents=True, exist_ok=True)
    if path := find_device(device_type, code):
        return path, DeviceData.read_file_as_json(str(path))
    return None, None


def find_device(device_type: str, code) -> Path | None:
    """Return the path of a device file."""
    for folder in FOLDERS:
        path = BASE / folder / device_type / f"{code}.json"
        if path.exists():
            return path
    return None


def _read_header(path: Path) -> dict:
    """Read a device file up to its commands, which take most of its size."""
    header = []
    with path.open(encoding="utf-8") as file:
        for line in file:
            before, found, _ = line.partition('"commands"')
            header.append(before)
            if found:
                break
    try:
        data = json.loads("".join(header).rstrip().rstrip(",") + "}")
    except ValueError:
        data = {}
    if "manufacturer" in data and "supportedModels" in data:
        return data
    # The attributes are in another order.
    return json.loads(path.read_text(encoding="utf-8"))


def list_devices(device_type: str) -> list[DeviceFile]:
    """Return the device files of a type, sorted by manufacturer and code."""
    found = {}
    for folder in FOLDERS:
        for path in (BASE / folder / device_type).glob("*.json"):
            if path.stem in found or not (path.stem.isascii() and path.stem.isdigit()):
                continue
            try:
                header = _read_header(path)
                found[path.stem] = DeviceFile(
                    path.stem,
                    brand(header["manufacturer"]),
                    tuple(str(model) for model in header["supportedModels"]),
                    folder == CUSTOM,
                )
            except (
                OSError,
                ValueError,
                KeyError,
                TypeError,
                AttributeError,
                RecursionError,
            ) as err:
                _LOGGER.warning("Ignoring the device file '%s': %s", path, err)
    return sorted(
        found.values(), key=lambda file: (file.manufacturer.lower(), int(file.code))
    )
