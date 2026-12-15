---
status: accepted
date: 2026-12-04
---

# The scheduled ingestion on Windows runs a GUI launcher, so that no console window opens

The entry of the scheduled ingestion on Windows is a console program: `ai-effort-ledger.exe`, the launcher that
`[project.scripts]` gives, which the Task Scheduler starts with the logon type `InteractiveToken` and the setting
`Hidden`. That setting takes the entry out of the list of the Task Scheduler window; it keeps no window of the program
away, so a console window, or a Windows Terminal window where that is the default terminal, shows for the time of each
daily run. The other ways to keep the window away change who runs the entry or rest on something that no documentation
promises (`docs/research/hidden-window-2026-12.md`). Therefore the package ships a second launcher, the GUI launcher
`ai-effort-ledgerw`, from `[project.gui-scripts]`: a program of the GUI subsystem, which Windows starts with no
console. On Windows the entry of the scheduled ingestion runs the GUI launcher when it is beside the command, and the
command otherwise. The logon type `InteractiveToken` stays, the command accepts that its standard streams are `None`,
and the launcher gives back the exit code of the command, so the Task Scheduler still records a failed run.

## Considered Options

- **The logon type `S4U` with the console launcher**: no window, and the run also happens while the person is logged
  off; but it needs the right "Log on as a batch job", which the policy of a domain can withhold, and it changes the
  profile and the network of the run.
- **The logon type `Password`**: no window while the person is logged off; but setup asks for the password, the Task
  Scheduler stores it, and the entry fails when the password changes.
- **`conhost.exe --headless`**: a switch that no documentation of Microsoft describes.
- **`pythonw.exe -m`, a `.vbs` file, `pwsh -WindowStyle Hidden`**: the path of a private interpreter, a language that
  Windows deprecates, and a dependency on PowerShell 7, which can still show a window for an instant.
- **The entry of Phase 1**, unchanged: a window for the time of each run.

## Consequences

- A second launcher name is installed on every operating system, by `uv tool install` and by pip; the glossary names
  it the GUI launcher.
- Under the GUI launcher, `main` runs with `sys.stdout` and `sys.stderr` set to `None`: the command line writes
  through a guard, and a test runs `main` with no stream.
- A command that creates the entry names the launcher or the command. An entry created while the launcher is not
  beside the command runs the command, and shows its window, until a command creates the entry again.
- Setup looks for the launcher beside the absolute path of the installed command; when the ledger finds no absolute
  path, the entry names neither (`installed_command_not_found`).
- The run still happens only while the person is logged on, because the entry keeps `InteractiveToken`.
- Not verified on 2026-12-04: the streams of the launcher under the Task Scheduler, and its behaviour under pipx. The
  check by hand that precedes a release runs the entry on a real Windows machine after `uv tool install`.
