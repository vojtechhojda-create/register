"""Data na disku: aliasy, nastavení, historie posledního příkazu a presety."""

import difflib
import json
import os
from pathlib import Path

from . import ui
from .custom import CUSTOM_ALIASES, DEFAULT_CONFIG

BUILTIN_PRESETS = Path(__file__).with_name("presets.json")
ALLOWED_VALUES = {"shell": ("powershell", "cmd", "sh"), "list_sort": ("name", "command")}


def data_dir():
    base = os.environ.get("APPDATA") or str(Path.home() / ".config")
    return Path(base) / "register"


def aliases_path():
    return data_dir() / "aliases.json"


def config_path():
    return data_dir() / "config.json"


def last_path():
    return data_dir() / "last.json"


def presets_dir():
    return data_dir() / "presets"


def read_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        raise ui.RegisterError(f"Nelze načíst {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ui.RegisterError(f"{path} musí obsahovat JSON objekt.")
    return data


def write_json(path, data):
    tmp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except OSError as exc:
        raise ui.RegisterError(f"Nelze zapsat {path}: {exc}") from exc


def _read_aliases(path):
    data = read_json(path)
    if not all(isinstance(value, str) for value in data.values()):
        raise ui.RegisterError(f"{path}: každý příkaz musí být text.")
    return data


def load_config():
    config = dict(DEFAULT_CONFIG)
    stored = read_json(config_path())
    unknown = sorted(set(stored) - set(config))
    if unknown:
        ui.warn(f"Neznámé klíče v config.json ignoruji: {', '.join(unknown)}")
    for key in set(stored) & set(config):
        value = stored[key]
        valid = type(value) is type(config[key]) and value in ALLOWED_VALUES.get(key, (value,))
        if not valid:
            raise ui.RegisterError(f"Neplatná hodnota '{key}' v {config_path()}: {value!r}")
        config[key] = value
    return config


def ensure_config():
    if not config_path().exists():
        write_json(config_path(), DEFAULT_CONFIG)
    return config_path()


def save_last(name, arguments):
    write_json(last_path(), {"name": name, "arguments": list(arguments)})


def load_last():
    data = read_json(last_path())
    if not data.get("name"):
        raise ui.RegisterError("Zatím nebyl spuštěn žádný alias.")
    return data["name"], data.get("arguments", [])


def own_aliases():
    return _read_aliases(aliases_path())


def installed_presets():
    merged = {}
    for path in sorted(presets_dir().glob("*.json"), reverse=True):
        merged.update(_read_aliases(path))
    return merged


def builtin_groups():
    return read_json(BUILTIN_PRESETS)


def _builtin_aliases():
    merged = {}
    for group in builtin_groups().values():
        merged.update(group)
    return merged


def all_aliases():
    merged = _builtin_aliases()
    merged.update(installed_presets())
    merged.update(CUSTOM_ALIASES)
    merged.update(own_aliases())
    return merged


def find(name, suggest=True):
    aliases = all_aliases()
    if name not in aliases:
        hint = ""
        if suggest:
            close = difflib.get_close_matches(name, aliases.keys(), n=3, cutoff=0.6)
            if close:
                hint = f" Myslel jsi: {', '.join(close)}?"
        raise ui.RegisterError(f"Alias '{name}' neexistuje.{hint}")
    return aliases[name]


def save_alias(name, command):
    aliases = own_aliases()
    aliases[name] = command
    write_json(aliases_path(), aliases)


def remove_alias(name):
    aliases = own_aliases()
    if name not in aliases:
        find(name)
        raise ui.RegisterError(f"'{name}' pochází z custom.py nebo presetu, smazat ho nelze.")
    del aliases[name]
    write_json(aliases_path(), aliases)


def preset_groups():
    groups = dict(builtin_groups())
    for path in sorted(presets_dir().glob("*.json")):
        groups[path.stem] = _read_aliases(path)
    return groups


def preset_path(group):
    return presets_dir() / f"{group}.json"