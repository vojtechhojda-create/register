register

Short aliases for long commands. Built with the Python standard library only (Python 3.9+).

Installation

bash
pip install vojtechhojda-register
Při použití kódu buďte obezřetní.
Enable tab completion (use --uninstall to remove):
bash
register completion --install
Při použití kódu buďte obezřetní.

Upgrading from 1.x

Your existing aliases are imported automatically on the first run. Legacy syntax (register name : cmd, --list, --delete) still works and will prompt you with the updated commands.
Note: Settings modified directly in custom.py are overwritten on upgrade. Move custom settings to config.json instead.

Commands


Basic Usage


Command	Description
register <alias> [args...]
	Run an alias (extra arguments are appended)
register <alias> --show
	Print the resolved command without running it
register add <name> <cmd>
	Save a new alias
register add --local <name> <cmd>
	Save an alias for the current project only
register edit <name>
	Edit an existing alias
register rm <name>
	Remove an alias
register rename <old> <new>
	Rename an alias
register undo
	Revert the last alias change

Basic UsageExportovat do Tabulek

Browsing & Inspection


Command	Description
register list
	List all available aliases
register search <text>
	Search aliases by name or command
register info <name>
	Show where an alias is defined
register copy <name>
	Copy the command to the clipboard
register pick
	Interactively choose and run an alias
register last
	Rerun the last executed alias
register history
	View recently run aliases
register top
	Show usage statistics

Browsing & InspectionExportovat do Tabulek

Execution Workflows


Command	Description
register chain a b c
	Run multiple aliases sequentially
register parallel a b
	Run multiple aliases simultaneously
register watch <alias>
	Rerun an alias automatically when files change
register retry <n> <alias>
	Repeat an alias up to n times until it succeeds
register bench <n> <alias>
	Measure execution time over n runs
register app
	Launch a PowerShell session where aliases work without the register prefix

Execution WorkflowsExportovat do Tabulek

Presets & Project Detection


Command	Description
register presets [group...]
	List or install built-in preset groups
register presets <group> --show
	Inspect commands inside a preset group
register presets <group> --remove
	Uninstall a preset group
register presets --update
	Refresh downloaded presets
register presets --from <source>
	Install a preset from a URL or gh:user/repo/file.json (after review)
register detect
	Generate project aliases based on the current folder

Presets & Project DetectionExportovat do Tabulek

Sync, Backup & Maintenance


Command	Description
register sync [--remote url]
	Sync aliases using a private Git repository
register export <file>
	Export aliases to a file
register import <file>
	Import aliases from a file
register config
	Edit config.json settings
register custom
	Edit custom.py
register doctor
	Check installation health
register path
	Display the data folder path
register update
	Upgrade via pip (not supported for editable installs)

Sync, Backup & MaintenanceExportovat do Tabulek

Placeholders

Use placeholders to inject dynamic arguments or context into your aliases:
bash
register add co "git commit -m {{1}}; git push"
register co "fix bug"
Při použití kódu buďte obezřetní.

Placeholder	Meaning
{{1}}
	First argument (required)
{{1:main}}
	First argument, defaults to main if omitted
{{*}}
	All remaining arguments not matched by a numbered placeholder
{{cwd}}
	Current working directory

PlaceholdersExportovat do Tabulek

Longer Scripts

You can define multi-line scripts in presets using a list of strings:
json
{
  "hello": [
    "$name = {{1:world}}",
    "Write-Output \"Hello $name\""
  ]
}
Při použití kódu buďte obezřetní.
Alternatively, save an existing script file directly as an alias:
bash
register add --file deploy.ps1 deploy
Při použití kódu buďte obezřetní.
Note: Multi-line scripts accept arguments exclusively through placeholders.

Configuration & Data Storage


Alias Priority

When resolving an alias name, register checks sources in the following order (highest priority first):
1. .register.json (project-level)
2. aliases.json (user aliases)
3. custom.py
4. User presets
5. Built-in presets (src/register_cli/presets/)

Project Aliases (.register.json)

A project-specific .register.json file uses a simple key-value format:
json
{
  "dev": "npm run dev"
}
Při použití kódu buďte obezřetní.
For security, you will be prompted to trust .register.json whenever it is newly created or modified.

Data Location & Security

• Application data is stored in %APPDATA%\register.
• history.json records recent arguments—do not pass passwords or sensitive secrets as arguments.

Development

Run the test suite using unittest:
bash
python -m unittest discover -s tests -v
Při použití kódu buďte obezřetní.
