# register

Short aliases for long commands. Standard library only, Python 3.9+.

## Install

```bash
pip install vojtechhojda-register
```

Enable tab completion (undo with `--uninstall`):

```bash
register completion --install
```

### Upgrading from 1.x

Your aliases are imported on the first run. The old forms (`register name : cmd`, `--list`, `--delete`) still work and tell you the new one.

> **Note:** Settings changed by editing `custom.py` are lost on upgrade. Put them in `config.json` instead.

---

## Commands

### Core & Management

| Command | What it does |
| :--- | :--- |
| `register <alias> [args...]` | Run an alias, arguments are appended |
| `register <alias> --show` | Print the command without running it |
| `register add <name> <cmd>` | Save an alias |
| `register add --local <name> <cmd>` | Save an alias for this project only |
| `register edit <name>` | Change an existing alias |
| `register rm <name>` | Remove an alias |
| `register rename <old> <new>` | Rename your alias |
| `register undo` | Revert the last alias change |

### Discovery & History

| Command | What it does |
| :--- | :--- |
| `register list` | List saved aliases |
| `register search <text>` | Search aliases by text |
| `register pick` | Interactive choice |
| `register last` | Rerun the last alias |
| `register top` | Show usage statistics |
| `register history` | Recently run aliases |
| `register info <name>` | Show where an alias comes from |
| `register copy <name>` | Copy the command to the clipboard |

### Execution Modes

| Command | What it does |
| :--- | :--- |
| `register chain a b c` | Run aliases one after another |
| `register parallel a b` | Run aliases at once |
| `register watch <alias>` | Rerun when files change |
| `register retry <n> <alias>` | Repeat until success |
| `register bench <n> <alias>` | Measure run time |
| `register app` | Open PowerShell where aliases work without `register` |

### Presets & Project Setup

| Command | What it does |
| :--- | :--- |
| `register presets [group...]` | List or install preset groups |
| `register presets <group> --show` | Inspect a preset group |
| `register presets <group> --remove` | Uninstall a preset group |
| `register presets --update` | Refresh downloaded presets |
| `register presets --from <url or gh:user/repo/file.json>` | Install a preset from the web after review |
| `register detect` | Create project aliases from this folder |

### Sync, Config & Maintenance

| Command | What it does |
| :--- | :--- |
| `register sync [--remote url]` | Keep your aliases in a private git repository |
| `register export <file>` | Export aliases to a file |
| `register import <file>` | Import aliases from a file |
| `register config` | Edit `config.json` settings |
| `register custom` | Edit `custom.py` |
| `register doctor` | Check the installation |
| `register path` | Show the data folder |
| `register update` | `pip` upgrade (not for editable installs) |

---

## Placeholders

```bash
register add co "git commit -m {{1}}; git push"
register co "fix bug"
```

| Placeholder | Meaning |
| :--- | :--- |
| `{{1}}` | First argument, required |
| `{{1:main}}` | First argument, `main` if missing |
| `{{*}}` | All arguments not used by a number |
| `{{cwd}}` | Current folder |

---

## Longer scripts

A preset value can be a list of lines:

```json
{
  "hello": [
    "\$name = {{1:world}}",
    "Write-Output \"Hello \$name\""
  ]
}
```

Or save a script file as an alias:

```bash
register add --file deploy.ps1 deploy
```

> **Note:** Multi-line scripts take arguments only through placeholders.

---

## Configuration & Storage

### Alias priority

1. `.register.json` (project)
2. `aliases.json`
3. `custom.py`
4. User presets
5. Built-in presets (`src/register_cli/presets/`)

### Project aliases

A `.register.json` looks like:

```json
{
  "dev": "npm run dev"
}
```

You are asked to trust it when it is new or changed.

### Data & Security

* Data lives in `%APPDATA%\register`.
* `history.json` stores the last arguments, so **do not pass passwords as arguments**.

---

## Development

```bash
python -m unittest discover -s tests -v
```
