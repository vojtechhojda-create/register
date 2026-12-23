# register

Krátké aliasy pro dlouhé příkazy. Jen standardní knihovna, Python 3.9+.

## Instalace

```powershell
pip install -e .
```

## Příkazy

| Příkaz | Co dělá |
|---|---|
| `register <alias> [args...]` | spustí alias, argumenty připojí na konec |
| `register add <name> <cmd>` | uloží alias |
| `register list` | vypíše aliasy |
| `register rm <name>` | smaže vlastní alias |
| `register edit <name> [cmd]` | upraví alias |
| `register search <text>` | hledá v názvech i příkazech |
| `register presets [group]` | vypíše skupiny nebo jednu nainstaluje |
| `register config` | otevře `config.json` |
| `register custom` | otevře `custom.py` |
| `register help`, `register --version` | nápověda, verze |

Příkaz s `;`, `|` nebo `&` dej při ukládání do uvozovek:

```powershell
register add save "git add -A; git commit -m"
register save "moje zpráva"
```

## Priorita aliasů

1. `%APPDATA%\register\aliases.json`
2. `CUSTOM_ALIASES` v `custom.py`
3. `%APPDATA%\register\presets\*.json` (podle abecedy souborů)
4. zabudovaný `presets.json`

Zabudované presety fungují i bez instalace. `register presets <group>` zkopíruje
skupinu do složky `presets\`, kde ji můžeš upravit a kde se ukáže v `list`.

## Nastavení

`config.json` má přednost před `DEFAULT_CONFIG` v `custom.py`.
`list_sort` je `name` nebo `command`, `shell` je `powershell`, `cmd` nebo `sh`.
