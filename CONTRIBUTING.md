# Contributing

Questions, bugs and codes that are wrong or missing go to the [issues](https://github.com/charliejgallo/DOMCOM-SmartIR/issues). A security problem is reported in private: see [SECURITY.md](SECURITY.md).

Pull requests are welcome. Say in them what you checked, and whether it was on a computer or on the equipment.

## Device files

A device file holds the codes of one remote. Its format is described in [Codes syntax](docs/CODES_SYNTAX.md).

### For your own use

Put the file in `config/custom_components/smartir/custom_codes/<type>/<number>.json`, where `<type>` is `climate`, `fan`, `media_player` or `light`. That folder is kept on every update and is read before the library, so the file can also replace one of the library. This needs no pull request.

### For the library

1. A new file goes in `codes/<type>/<number>.json`, with the next free number of its type: one that no file in that folder uses. Do not take 8200 to 8499, which `tools/sync_upstream.py` keeps for files of the original project whose number is taken here.
2. To correct a file, change it where it is and keep its number.
3. Validate the files and write the tables again. Both commands run from the root of the repository:

   ```bash
   pip install homeassistant
   python3 test_device_data.py codes/*/*.json
   python3 tools/build_code_tables.py
   ```

   The first one says what is wrong with a file, and needs Home Assistant because the validator is part of the integration. The second one writes the tables of [the code library](docs/CODES.md) from the files.
4. A new file changes the totals written in the README. The tests fail until they match.
5. In the pull request, give the brand and the model of the equipment, the model of the remote if it has one, what learned the codes, and whether you tried them on the equipment.

### Files ending in `.invalid`

`codes/climate` has 19 files that end in `.invalid` instead of `.json`. They are device files that the validator rejects, kept as they were in the project this one starts from. Nothing uses them: the integration only reads `.json`, so they cannot be chosen, the validation above only takes `.json`, and the release leaves them out of `smartir.zip`.

Sixteen of them already have a working `.json` with the same number, brought later from the original project by `tools/sync_upstream.py`. Three have none: 1801, 2540 and 8800. [UPSTREAM_SYNC.md](docs/UPSTREAM_SYNC.md) says why, under *Rejected*.

To repair one, correct it until the validator accepts it and save it as `<number>.json`:

```bash
python3 test_device_data.py codes/climate/1801.invalid
```

`tools/sync_upstream.py --apply` does the same by itself when the original project has a valid file of the same device with that number.

## Tests

```bash
pip install homeassistant infrared-protocols pytest
cp -R codes custom_components/smartir/
python3 -m pytest tests
```

The component reads its codes from `custom_components/smartir/codes`, which git ignores: copy them again after changing a device file. The checks of GitHub run these commands with Python 3.14 on every pull request, together with the validation of the device files, hassfest and the Marketplace action.

## Licence

The repository is published under the [MIT licence](LICENSE). The code and the device files you contribute are published under it too.

- Send only captures that you have the right to publish: the ones you made from your own remote, or files whose licence allows it.
- If the file comes from another project, say where: the author and the link are credited, as in the [Credits](README.md#credits) and in [COMMUNITY_SOURCES.md](docs/COMMUNITY_SOURCES.md).
- Files from a source without a licence cannot be accepted.
