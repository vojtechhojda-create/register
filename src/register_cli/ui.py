"""Veškeré výpisy. Vzhled se bere z UI_CONFIG v custom.py."""

import os
import sys

from .custom import DEFAULT_CONFIG, UI_CONFIG


class RegisterError(Exception):
    """Očekávaná chyba, která se uživateli ukáže bez tracebacku."""


_use_color = DEFAULT_CONFIG["color"]


def setup(color):
    """Zapne nebo vypne barvy a připraví konzoli."""
    global _use_color
    _use_color = color
    for stream in (sys.stdout, sys.stderr):
        # Staré kódování (např. cp1250) nesmí shodit program kvůli symbolu.
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    if os.name == "nt":
        os.system("")  # zapne ANSI sekvence ve Windows konzoli


def _paint(text, role, stream=None):
    stream = stream or sys.stdout
    if not _use_color or "NO_COLOR" in os.environ or not stream.isatty():
        return text
    return f"\033[{UI_CONFIG['colors'][role]}m{text}\033[0m"


def _message(kind, text, stream):
    symbol = _paint(UI_CONFIG["symbols"][kind], kind, stream)
    print(f"{symbol} {text}", file=stream)


def ok(text):
    _message("ok", text, sys.stdout)


def warn(text):
    _message("warn", text, sys.stderr)


def error(text):
    _message("err", text, sys.stderr)


def info(text):
    print(text)


def title(text):
    line = UI_CONFIG["separator_char"] * UI_CONFIG["separator_width"]
    print(_paint(text, "title"))
    print(_paint(line, "separator"))


def row(name, command):
    padded = name.ljust(UI_CONFIG["name_width"])
    print(UI_CONFIG["row_format"].format(
        name=_paint(padded, "name"),
        arrow=_paint(UI_CONFIG["symbols"]["arrow"], "arrow"),
        command=_paint(command, "command"),
    ))


def confirm(question):
    try:
        return input(f"{question} [y/N] ").strip().lower() in ("y", "yes", "a", "ano")
    except EOFError:
        return False


def ask(question):
    try:
        return input(f"{question}: ").strip()
    except EOFError:
        return ""
