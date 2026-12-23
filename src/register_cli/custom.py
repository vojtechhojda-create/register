"""Tady si nástroj přizpůsobíš. Zbytek kódu měnit nemusíš."""

# 1) VLASTNÍ PŘÍKAZY:  "název": "příkaz",
CUSTOM_ALIASES = {
    # --- Git ---
    "gs": "git status -sb",
    "gl": "git log --oneline --graph --decorate -20",
    "gp": "git push",
    "gpl": "git pull --rebase",
    "gcm": "git commit -m",          # register gcm "moje zpráva"
    # --- Hack Club ---
    "hc": "Start-Process https://hackclub.com",
    "hcslack": "Start-Process https://slack.com",
    "hackatime": "Start-Process https://hackatime.hackclub.com",
    # --- Windows / systém ---
    "here": "explorer .",
    "ports": "Get-NetTCPConnection -State Listen | Sort-Object LocalPort",
    "myip": "(Invoke-RestMethod https://ipify.org)",
}

# 2) NEBEZPEČNÁ KLÍČOVÁ SLOVA (před spuštěním se zeptá na potvrzení)
DANGEROUS_KEYWORDS = [
    "rm -rf",
    "prune",
    "format ",
    "shutdown",
    "del /f",
    "Remove-Item -Recurse",
]

# 3) VÝCHOZÍ NASTAVENÍ (config.json má přednost)
DEFAULT_CONFIG = {
    "shell": "powershell",          # "powershell" | "cmd" | "sh"
    "color": True,
    "confirm_overwrite": True,
    "list_sort": "name",            # "name" | "command"
    "did_you_mean": True,           # Nápověda při překlepu (difflib)
    "warn_system_collision": True,  # Varování při kolizi se systémovým příkazem
}

# 4) VZHLED
UI_CONFIG = {
    "symbols": {"ok": "✓", "err": "✗", "warn": "!", "arrow": "→"},
    "colors": {
        "ok": "32",
        "err": "31",
        "warn": "33",
        "title": "1;36",
        "name": "1;32",
        "arrow": "90",
        "command": "0",
        "separator": "90",
    },
    "separator_char": "─",
    "separator_width": 60,
    "row_format": "  {name} {arrow} {command}",
    "name_width": 14,
}