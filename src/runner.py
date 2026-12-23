"""Spuštění příkazu ve zvoleném shellu, dry-run a ochrana nebezpečných příkazů."""

import os
import re
import shlex
import subprocess

from . import ui
from .custom import DANGEROUS_KEYWORDS

SAFE_ARGUMENT = re.compile(r"[\w\-./\\:=+]+")


def _quote(argument, shell):
    if SAFE_ARGUMENT.fullmatch(argument):
        return argument
    if shell == "powershell":
        return "'" + argument.replace("'", "''") + "'"
    if shell == "cmd":
        return '"' + argument.replace('"', '""') + '"'
    return shlex.quote(argument)


def _invocation(command, shell):
    if shell == "powershell":
        script = (
            f"{command}\n"
            "$ok = $?; if ($LASTEXITCODE) { exit $LASTEXITCODE }; if (-not $ok) { exit 1 }"
        )
        executable = "powershell" if os.name == "nt" else "pwsh"
        return [executable, "-NoProfile", "-Command", script]
    if shell == "cmd":
        return f'cmd /d /s /c "{command}"'
    return ["sh", "-c", command]


def _is_dangerous(command):
    low = command.lower()
    return any(kw.lower() in low for kw in DANGEROUS_KEYWORDS)


def run(command, arguments, shell, dry_run=False):
    """Připojí argumenty na konec příkazu, zkontroluje bezpečnost a spustí ho."""
    full = " ".join([command, *(_quote(a, shell) for a in arguments)])

    if dry_run:
        ui.row("dry-run", full)
        return 0

    if _is_dangerous(full):
        if not ui.confirm(f"Nebezpečný příkaz '{full}'. Spustit?"):
            ui.warn("Zrušeno.")
            return 0

    try:
        return subprocess.run(_invocation(full, shell)).returncode
    except FileNotFoundError as exc:
        raise ui.RegisterError(f"Shell '{shell}' nebyl nalezen.") from exc
    except KeyboardInterrupt:
        return 130