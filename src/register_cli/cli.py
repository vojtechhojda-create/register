"""Argumenty příkazové řádky a jejich předání ostatním modulům."""

import argparse
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from . import __version__, custom, runner, store, ui

COMMANDS = ("add", "list", "rm", "edit", "search", "presets", "config", "custom", "last", "completion", "help")

PS_COMPLETION = """Register-ArgumentCompleter -Native -CommandName register -ScriptBlock {
    param($wordToComplete, $commandAst, $cursorPosition)
    $words = $commandAst.CommandElements | Select-Object -Skip 1 | ForEach-Object { $_.ToString() }
    if ($wordToComplete -eq '') { $words += '' }
    register __complete @words | ForEach-Object {
        $v, $d = $_ -split "`t", 2
        if (-not $d) { $d = $v }
        [System.Management.Automation.CompletionResult]::new($v, $v, 'ParameterValue', $d)
    }
}"""


def build_parser():
    parser = argparse.ArgumentParser(
        prog="register",
        usage="register <alias> [args...] [--show] | register <příkaz> ...",
        description="Krátké aliasy pro dlouhé příkazy.",
    )
    parser.add_argument("--version", action="version", version=f"register {__version__}")
    sub = parser.add_subparsers(dest="action", metavar="příkaz")

    add = sub.add_parser("add", help="uloží alias")
    add.add_argument("name")
    add.add_argument("cmd", nargs=argparse.REMAINDER)
    sub.add_parser("list", help="vypíše aliasy")
    sub.add_parser("rm", help="smaže vlastní alias").add_argument("name")
    edit = sub.add_parser("edit", help="upraví alias")
    edit.add_argument("name")
    edit.add_argument("cmd", nargs=argparse.REMAINDER)
    sub.add_parser("search", help="hledá v aliasech").add_argument("text")
    sub.add_parser("presets", help="skupiny presetů").add_argument("group", nargs="?")
    sub.add_parser("last", help="znovu spustí poslední použitý alias")
    sub.add_parser("config", help="otevře config.json")
    sub.add_parser("custom", help="otevře custom.py")
    comp = sub.add_parser("completion", help="doplňování pro PowerShell")
    comp.add_argument("mode", choices=["powershell", "install"], nargs="?", default="powershell")
    sub.add_parser("help", help="nápověda")
    return parser


def open_in_editor(path):
    editor = os.environ.get("EDITOR")
    try:
        if editor:
            subprocess.run([*shlex.split(editor, posix=os.name != "nt"), str(path)])
        elif os.name == "nt":
            try:
                os.startfile(path, "edit")
            except OSError:
                subprocess.Popen(["notepad", str(path)])
        else:
            ui.info(str(path))
            return
    except OSError as exc:
        raise ui.RegisterError(f"Editor nelze spustit: {exc}. Soubor: {path}") from exc
    ui.ok(f"Otevírám {path}")


def _sorted(aliases, sort_by):
    index = 1 if sort_by == "command" else 0
    return sorted(aliases.items(), key=lambda item: item[index].lower())


def _print_section(heading, aliases, sort_by):
    ui.title(heading)
    if not aliases:
        ui.info("  (nic)")
    for name, command in _sorted(aliases, sort_by):
        ui.row(name, command)


def cmd_add(args, config):
    command = " ".join(args.cmd).strip()
    if not command or args.name in COMMANDS or args.name.startswith("-") or " " in args.name:
        raise ui.RegisterError("Použití: register add <name> <cmd> (name bez mezer a mimo příkazy nástroje).")

    if config.get("warn_system_collision", True) and shutil.which(args.name):
        ui.warn(f"Název '{args.name}' koliduje se systémovým příkazem ve Windows/PATH.")

    exists = args.name in store.own_aliases()
    if exists and config["confirm_overwrite"] and not ui.confirm("Overwrite?"):
        ui.warn("Zrušeno.")
        return
    store.save_alias(args.name, command)
    ui.ok(f"Uloženo: {args.name}")


def cmd_list(args, config):
    own = store.own_aliases()
    mine = {**custom.CUSTOM_ALIASES, **own}
    presets = {k: v for k, v in store.installed_presets().items() if k not in mine}
    _print_section("Vlastní / custom", mine, config["list_sort"])
    ui.info("")
    _print_section("Nainstalované presety", presets, config["list_sort"])


def cmd_rm(args, config):
    store.remove_alias(args.name)
    ui.ok(f"Smazáno: {args.name}")


def cmd_edit(args, config):
    current = store.find(args.name, suggest=config.get("did_you_mean", True))
    command = " ".join(args.cmd).strip()
    if not command:
        ui.info(f"Současný příkaz: {current}")
        command = ui.ask("Nový příkaz (Enter = beze změny)")
    if not command:
        ui.warn("Beze změny.")
        return
    store.save_alias(args.name, command)
    ui.ok(f"Upraveno: {args.name}")


def cmd_search(args, config):
    needle = args.text.lower()
    found = {
        name: command
        for name, command in store.all_aliases().items()
        if needle in name.lower() or needle in command.lower()
    }
    _print_section(f"Výsledky pro '{args.text}'", found, config["list_sort"])


def cmd_presets(args, config):
    groups = store.preset_groups()
    if not args.group:
        ui.title("Skupiny presetů")
        for name, aliases in sorted(groups.items()):
            ui.row(name, ", ".join(aliases))
        return
    if args.group not in groups:
        raise ui.RegisterError(f"Skupina '{args.group}' neexistuje.")
    target = store.preset_path(args.group)
    if target.exists():
        if args.group not in store.builtin_groups():
            ui.ok(f"Skupina '{args.group}' už je nainstalovaná.")
            return
        if config["confirm_overwrite"] and not ui.confirm("Overwrite?"):
            ui.warn("Zrušeno.")
            return
    aliases = store.builtin_groups().get(args.group, groups[args.group])
    store.write_json(target, aliases)
    ui.ok(f"Nainstalováno: {args.group} ({len(aliases)} aliasů)")


def cmd_last(args, config):
    name, extra = store.load_last()
    cmd = store.find(name, suggest=config.get("did_you_mean", True))
    ui.info(f"Opakuji: {name} {' '.join(extra)}".strip())
    return runner.run(cmd, extra, config["shell"])


def cmd_config(args, config):
    open_in_editor(store.ensure_config())


def cmd_custom(args, config):
    open_in_editor(Path(custom.__file__))


def cmd_completion(args, config):
    if args.mode == "powershell":
        print(PS_COMPLETION)
        return
    res = subprocess.run(["powershell", "-NoProfile", "-Command", "echo $PROFILE"], capture_output=True, text=True)
    profile = Path(res.stdout.strip())
    if "OneDrive" in str(profile) and not profile.parent.parent.exists():
        profile = Path.home() / "Documents" / "WindowsPowerShell" / "Microsoft.PowerShell_profile.ps1"
    if not ui.confirm(f"Upravit PowerShell profil ({profile})?"):
        ui.warn("Zrušeno.")
        return
    profile.parent.mkdir(parents=True, exist_ok=True)
    existing = profile.read_text(encoding="utf-8") if profile.exists() else ""
    if "Register-ArgumentCompleter -Native -CommandName register" not in existing:
        profile.write_text(existing.rstrip() + "\n\n" + PS_COMPLETION + "\n", encoding="utf-8")
    ui.ok(f"Doplňování zapsáno do {profile}")


def _handle_complete(words):
    cur = words[-1] if words else ""
    prev = words[:-1]
    aliases = store.all_aliases()
    if not prev:
        items = [(c, "příkaz") for c in COMMANDS if c != "help"] + list(aliases.items())
    elif prev in ("rm", "edit") and len(prev) == 1:
        items = list(aliases.items())
    elif prev == "presets" and len(prev) == 1:
        items = [(g, "skupina") for g in store.preset_groups()]
    else:
        items = []
    for k, v in sorted(items):
        if k.startswith(cur):
            print(f"{k}\t{v}")


HANDLERS = {
    "add": cmd_add,
    "list": cmd_list,
    "rm": cmd_rm,
    "edit": cmd_edit,
    "search": cmd_search,
    "presets": cmd_presets,
    "last": cmd_last,
    "config": cmd_config,
    "custom": cmd_custom,
    "completion": cmd_completion,
}


def _dispatch(argv):
    if argv and argv[0] == "__complete":
        _handle_complete(argv[1:])
        return 0

    if argv and argv[0] not in COMMANDS and not argv[0].startswith("-"):
        config = store.load_config()
        ui.setup(config["color"])
        dry_run = "--show" in argv[1:]
        extra = [a for a in argv[1:] if a != "--show"]
        cmd = store.find(argv[0], suggest=config.get("did_you_mean", True))
        if not dry_run:
            store.save_last(argv[0], extra)
        return runner.run(cmd, extra, config["shell"], dry_run=dry_run)

    parser = build_parser()
    args = parser.parse_args(argv)
    if args.action in (None, "help"):
        parser.print_help()
        return 0
    repair = args.action in ("config", "custom")
    config = dict(custom.DEFAULT_CONFIG) if repair else store.load_config()
    ui.setup(config["color"])
    res = HANDLERS[args.action](args, config)
    return res if isinstance(res, int) else 0


def main(argv=None):
    ui.setup(custom.DEFAULT_CONFIG["color"])
    try:
        return _dispatch(sys.argv[1:] if argv is None else argv)
    except ui.RegisterError as exc:
        ui.error(str(exc))
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
