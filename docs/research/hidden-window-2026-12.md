# A console program started by the Task Scheduler without a visible window — research of December 2026

Point-in-time note. It records what the documentation of the Task Scheduler and of the Windows console, the PyPA
specifications, the documentation and the source of uv and pip, and the CPython documentation say about the ways to
keep a console window away when the Task Scheduler runs the command `ai-effort-ledger`. It is the evidence for the
choice of the mechanism of the entry of the scheduled ingestion on Windows. Facts are the state on 2026-12-04, the date
every source below was read; the pages and the source files change, and this file is not updated. The specifications
(`docs/spec/ingestion.md`) and `src/ai_effort_ledger/platform/scheduler.py` are the current truth of the product.

## The question

`docs/spec/ingestion.md` › Frequency says that the entry `ai-effort-ledger-ingest` runs the absolute path of the
command `ai-effort-ledger` with `ingest --store <store folder>` "without a visible window where the scheduler allows
it". `_windows_xml` in `src/ai_effort_ledger/platform/scheduler.py` writes Task Scheduler XML with
`<LogonType>InteractiveToken</LogonType>` and `<Hidden>true</Hidden>`, and `schtasks /Create /TN ... /XML <file> /F`
registers it. The command is the console launcher `ai-effort-ledger.exe` that `uv tool install` or `pip` writes from
`[project.scripts]` of `pyproject.toml`. Which mechanisms keep the console window away, and what does each cost?

## Method

Microsoft Learn pages were fetched and searched for each question; quotes are copied from them. The PyPA
specifications, the flit and uv documentation, and the CPython documentation were fetched the same way. Where no page
answers (uv and pip launchers), the source files of `astral-sh/uv`, `pypa/pip`, and `vsajip/simple_launcher` (the
launcher that distlib, and so pip, ships) on their main branches were read; a quote of a source file is a quote of a
code comment or a line. The `--headless` switch of `conhost.exe` was searched on Microsoft Learn and in the source of
`microsoft/terminal`. No entry was created or changed on the machine and no launcher was run.

## 1. Why the entry of today can show a window

The setting `Hidden` concerns the list of the Task Scheduler window, not the window of the program:

> Specifies that the task will not be visible in the UI by default. However, administrators can override this setting
> through the use of a "master switch" that makes all tasks visible in the UI.

(Hidden (settingsType) Element)

The logon type `InteractiveToken` runs the program in the desktop of the person who is logged on:

> InteractiveToken: User must already be logged on. The task will be run only in an existing interactive session.

(LogonType (principalType) Element)

A console launcher is a console process, and a console process that has no console gets a new one with a window:

> The system creates a new console when it starts a *console process*, a character-mode process whose entry point is
> the **main** function.

> Creating a new console results in a new console window, as well as separate I/O buffers for output to the screen and
> input from the user.

> GUI processes are not attached to a console when they are created.

(Creation of a Console)

> The same thing happens for PowerShell, the system creates a new conhost window for any client not already connected
> to a terminal of some kind.

(Windows Terminal FAQ)

`[project.scripts]` gives a console launcher on Windows:

> `console_scripts` are wrapped in a console executable, so they are attached to a console and can use `sys.stdin`,
> `sys.stdout` and `sys.stderr` for input and output.

(Entry points specification)

So the entry of today is hidden from the list of the Task Scheduler window, and its run opens a console window in the
session of the person for the time of the ingestion. The docstring of `_windows_xml` says the same.

## 2. Logon type `S4U`

The logon type `S4U` runs the program in a desktop that the person does not see, with no stored password:

> `TASK_LOGON_S4U` Value: *2* The service will log the user on using Service For User (S4U), and the task will run in a
> non-interactive desktop. When an S4U logon is used, no password is stored by the system and there is no access to
> either the network or to encrypted files.

(TASK_LOGON_TYPE)

`schtasks` names the same mode `/NP`: "No password is stored. The task runs non-interactively as the given user. Only
local resources are available." (schtasks create)

A person who is not an administrator can register it for the account of the person without a password:

> When you register a task from a user account that is not a member of the Administrators group, then you do not need
> to specify a password when registering the task if you register the task to run under the security context of your
> account and you use the S4U or interactive logon type.

(Security Contexts for Tasks)

It runs only with the right "Log on as a batch job", which a client computer gives by default to administrators only;
the Task Scheduler grants it on its own, unless a domain policy sets the list:

> Tasks registered with the TASK\_LOGON\_PASSWORD or TASK\_LOGON\_S4U flag will only launch if the specified user has
> the Logon as Batch privilege enabled. Administrators and Backup Operators group users have this privilege enabled by
> default.

(Security Contexts for Tasks)

> Client Computer Effective Default Settings | Administrators

> Task Scheduler automatically grants this right when a user schedules a task. To override this behavior, use the
> Deny log on as a batch job User Rights Assignment setting.

> If you configure the **Log on as a batch job** setting by using domain-based Group Policy settings, the computer
> can't assign the user right to accounts that are used for scheduled jobs in the Task Scheduler.

(Log on as a batch job)

What `S4U` keeps and what it loses for the ingestion:

- It shows no window: the program runs in "a non-interactive desktop".
- It also runs while the person is logged off, which `InteractiveToken` does not do.
- It has no network and no encrypted files. The ledger never uses the network (`docs/spec/architecture.md`), but a
  store folder or a folder of native logs on a network drive, or a folder encrypted with EFS, stops being readable.
- It needs the batch logon right. On a computer whose domain policy sets that right, the entry can register and never
  run, and the ledger has no means to grant the right.
- No page read says whether the home folder of the person (`%USERPROFILE%`) and the environment of the person are
  present in an `S4U` run, nor whether `schtasks /Create /XML` asks for a password for an XML that names `S4U` (see the
  last section). The ingestion finds the native logs in the home folder, so both must be checked on a real machine.
- The XML needs a `<UserId>` with the account of the person, which `_windows_xml` does not write today.

## 3. Logon type `Password`

> `TASK_LOGON_PASSWORD` Value: *1* Use a password for logging on the user. The password must be supplied at
> registration time.

(TASK_LOGON_TYPE)

It is out: the Task Scheduler stores the password of the person, setup must ask for it, and the entry stops when the
password changes ("if the password for an account changes or expires, and you don't change the password saved in the
task, then the task won't run", schtasks create). It needs the same batch logon right as `S4U`.

## 4. A GUI-subsystem launcher: `[project.gui-scripts]`

The PyPA specifications define a second table whose launcher starts without a console on Windows and is an ordinary
launcher elsewhere:

> The `[project.gui-scripts]` table corresponds to the `gui_scripts` group in the entry points specification. Its
> format is the same as `[project.scripts]`.

(pyproject.toml specification)

> `gui_scripts` are wrapped in a GUI executable, so they can be started without a console, but cannot use standard
> streams unless application code redirects them.

> The difference between `console_scripts` and `gui_scripts` only affects Windows systems.

> Other platforms do not have the same distinction.

(Entry points specification)

The build backend of the project supports it: "A similar table called `[project.gui-scripts]` defines commands which
launch a GUI. This only makes a difference on Windows, where GUI scripts are run without a console." (flit:
pyproject.toml)

What uv writes. No page of the uv documentation names GUI entry points; the uv tools page says only "Tool executables
include all console entry points, script entry points, and binary scripts provided by a Python package." The source
answers:

- `crates/uv-install-wheel/src/wheel.rs` wraps each entry point in a Windows launcher with an `is_gui` flag
  (`windows_script_launcher(&launcher_python_script, is_gui, &launcher_executable)`), and for a GUI entry point picks
  the windowed interpreter: "Returns a [`PathBuf`] to `python[w].exe` for script execution", with
  "Only check for `pythonw.exe` on Windows." The name of the file is the key of the table plus `.exe`
  (`normalized_name.to_string() + std::env::consts::EXE_SUFFIX`). If `pythonw.exe` is missing, the function falls back
  to `python.exe`.
- `crates/uv-virtualenv/src/virtualenv.rs` writes `pythonw.exe` into the `Scripts` folder of a CPython environment
  ("For all other interpreters, copy `pythonw.exe`."); only GraalPy and Pyodide environments have none.
- `crates/uv-tool/src/lib.rs` finds the executables of a tool from the `RECORD` file of the package and keeps every
  file under the scripts folder ("Identify any installed binaries (both entrypoints and scripts from the `.data`
  directory)."), so a GUI launcher is copied to the executable folder of uv beside the console launcher.
- `crates/uv-trampoline/src/bounce.rs`, the launcher itself, waits for Python and exits with its exit code
  (`WaitForSingleObject(child_handle, INFINITE)`, `GetExitCodeProcess(child_handle, &mut exit_code)`,
  `exit_with_status(exit_code)`). In its GUI form it creates one window of style `0` whose parent is `HWND_MESSAGE`, a
  message-only window that is never shown, to end the "app starting" cursor, and destroys it at once.

What pip writes. `src/pip/_internal/operations/install/wheel.py` builds the GUI launchers with distlib:
`generated.extend(maker.make_multiple(gui_scripts_to_generate, {"gui": True}))`. The distlib launcher
(`simple_launcher/launcher.c`) runs the same wait in its GUI and console builds:
`WaitForSingleObjectEx(child_process_info.hProcess, INFINITE, FALSE);`,
`ok = GetExitCodeProcess(child_process_info.hProcess, &rc);`, `ExitProcess(rc);`.

The standard streams. A process started by a GUI launcher has no console, and Python gives it no streams:

> Under some conditions `stdin`, `stdout` and `stderr` as well as the original values `__stdin__`, `__stdout__` and
> `__stderr__` can be `None`. It is usually the case for Windows GUI apps that aren't connected to a console and Python
> apps started with **pythonw**.

(CPython: sys)

What this means for the ledger:

- No console and no window: `pythonw.exe` is a GUI process, and "GUI processes are not attached to a console when they
  are created". The logon type stays `InteractiveToken`, so nothing changes in who runs the entry, when, or with which
  rights, and no password or batch logon right is needed.
- The exit code reaches the Task Scheduler through both launchers, as above.
- The document that `ingest` writes to the standard output goes nowhere. Nothing reads it in a run of the Task
  Scheduler today either: an `Exec` action has only the child elements `Arguments`, `Command`, and
  `WorkingDirectory` (Exec (actionGroup) Element), none for the output.
- The code must accept `None` streams. `_utf8_streams` (`src/ai_effort_ledger/cli/__init__.py`) already skips a `None`
  stream, but the same module calls `sys.stderr.write(text)` (line 448), which fails on `None`, and the actions call
  `print`. The behaviour of `print` when `sys.stdout` is `None` is not stated in the documentation read here.
- The key cannot be `ai-effort-ledger`: both launchers are written as `<key>.exe` into the same folder. A second name
  (for example `ai-effort-ledgerw`, after `pythonw`) is installed on every platform; on Linux and macOS it is an
  ordinary launcher that runs the same entry point as `ai-effort-ledger`, and the entries of cron, systemd, and
  launchd keep `ai-effort-ledger`.
- Setup must find the second launcher. It sits in the same folder as `ai-effort-ledger.exe` when uv or pip installs the
  package, because both write every launcher into the scripts folder.

## 5. `conhost.exe --headless`

No Microsoft Learn page documents a `--headless` switch of `conhost.exe`. The switch exists in the source of the
console host (`src/host/ConsoleArguments.cpp` of `microsoft/terminal`:
`const std::wstring_view ConsoleArguments::HEADLESS_ARG = L"--headless";`) with no comment on its purpose; the comments
around it tie the arguments to the pseudoconsole and the hand-off to the default terminal ("NOTE: Thinking about adding
more commandline args that control conpty, for the Terminal?"). It is undocumented, so it is out.

## 6. `pythonw.exe -m`, a `.vbs` wrapper, and `pwsh -WindowStyle Hidden`

- `pythonw.exe -m ai_effort_ledger.cli`: windowless ("Each of these commands also has a windowed version that avoids
  creating a console window. These are `pyw`, `pythonw` and `pywmanager`.", CPython: Using Python on Windows), but the
  entry would name the interpreter inside the private environment of the tool, a path that uv and pip do not document
  and that changes with a reinstall. Not clean.
- A `.vbs` file run by `wscript.exe`: a second file that setup writes and the entry names, in a language that Windows
  deprecates: "VBScript is deprecated. In future releases of Windows, VBScript will be available as a feature on
  demand before its removal from the operating system." (Deprecated features in the Windows client, announced October
  2023). Out.
- `pwsh -WindowStyle Hidden -Command ...`: `pwsh` is itself a console process, so it gets a console at start before
  it applies "Sets the window style for the session. Valid values are Normal, Minimized, Maximized and Hidden."
  (about_Pwsh); no page says the window never shows. It also adds a dependency on PowerShell 7. Out.

## 7. Windows Terminal as the default terminal

> A default terminal is the terminal emulator that launches by default when opening a command line application.

(Windows Terminal as your default command line experience, 2021-12-14)

> This means that all command line applications will now automatically open in Windows Terminal.

> This update uses "Let Windows decide" as the default selection, which points to Windows Terminal.

(Windows Terminal is now the default in Windows 11, 2022-10-18; it needs Windows Terminal 1.15 or later.) The Learn page
of the setting still gives "Default value: Windows Console Host" (Windows Terminal Startup Settings).

The design note of the feature (`doc/specs/#492 - Default Terminal/spec.md` of `microsoft/terminal`) says the console
host decides from the `ShowWindow` information of the new process: "If the session is about to create a window, check
for registration of a delegated/updated console". So on Windows 11 the console window of the entry of today can open as
a Windows Terminal window instead of a `conhost` window; it is visible either way. The mechanisms above act before
that choice: a GUI-subsystem launcher creates no console, so there is nothing to hand off; `S4U` runs in a
non-interactive desktop. No page read says what the hand-off does for a console created in a non-interactive desktop.

## 8. Options and their costs

| Option | Window | Logon and rights | Change to the product | Other costs |
| :- | :- | :- | :- | :- |
| Today: console launcher, `InteractiveToken`, `Hidden` | A console or Windows Terminal window for the time of the run | Runs only while the person is logged on; no password; no batch right | None | The spec sentence holds only as "where the scheduler allows it" |
| A: `S4U` with the console launcher | None (non-interactive desktop) | Also runs while logged off; no password stored; needs "Log on as a batch job", which a domain policy can withhold | `<UserId>` and `S4U` in `_windows_xml` | No network drives, no EFS files; home folder and environment in the run not documented; `schtasks /XML` password prompt not documented |
| B: `Password` | None when run logged off | Stores the password; needs the batch right | Setup asks for a password | Breaks when the password changes; out |
| C: GUI launcher from `[project.gui-scripts]`, `InteractiveToken` | None (no console is created) | As today | A second key in `pyproject.toml`; the entry names the second launcher; the CLI accepts `None` streams | A second launcher name on every platform; the output of the run is lost (as today, unread) |
| D: `conhost.exe --headless` | Not documented | As today | The entry names `conhost.exe` | Undocumented switch; out |
| E: `pythonw.exe -m`, `.vbs`, `pwsh -WindowStyle Hidden` | None, none, a brief window not excluded | As today | The entry names a private path or a second file | Private path; deprecated VBScript; dependency on PowerShell 7; out |

## 9. Recommendation of this note

**Option C: a GUI-subsystem launcher from `[project.gui-scripts]`, with the logon type `InteractiveToken` kept.**
Reasons, from the facts above:

- It is the only option whose absence of a window rests on documented behaviour that does not depend on the policy of
  the machine: the PyPA specification ("can be started without a console") and the console documentation ("GUI
  processes are not attached to a console when they are created").
- It changes nothing in who runs the entry, when, or with which rights, so the batch logon right, the network, the
  home folder, and the password questions of option A do not arise.
- Both installers named in the question write it (uv in `uv-install-wheel` and `uv-tool`, pip through distlib), and
  both launchers keep the exit code of the run, so the Task Scheduler still records a failed run.
- It needs no new dependency; flit, the build backend, supports the table.
- It also takes the question of Windows Terminal away: with no console there is nothing to hand off.

Its costs are a second launcher name on every platform, a guard of the code for `None` streams (with a test that runs
`main` with `sys.stdout` and `sys.stderr` set to `None`), setup finding the second launcher beside the first, and a
smoke run on a real Windows machine after a `uv tool install`, because the folder of the launcher and the absence of a
window are checked there only. Option A stays the fallback if a second launcher name is refused; its batch logon right
and its home folder must then be checked on a managed machine first.

New terms for a spec (a GUI launcher, a second launcher name) need glossary entries first (CLAUDE.md › Language and
terms).

## Sources

| URL | Title | Date read | Primary | What it backs |
| :- | :- | :- | :- | :- |
| https://learn.microsoft.com/en-us/windows/win32/taskschd/taskschedulerschema-hidden-settingstype-element | Hidden (settingsType) Element | 2026-12-04 | Yes | §1 `Hidden` concerns the list of the Task Scheduler window only |
| https://learn.microsoft.com/en-us/windows/win32/taskschd/taskschedulerschema-logontype-principaltype-element | LogonType (principalType) Element | 2026-12-04 | Yes | §1 `InteractiveToken` runs in the existing interactive session; §2 `S4U` has no network or encrypted files |
| https://learn.microsoft.com/en-us/windows/win32/api/taskschd/ne-taskschd-task_logon_type | TASK_LOGON_TYPE | 2026-12-04 | Yes | §2 `S4U` runs in a non-interactive desktop; §3 `Password` |
| https://learn.microsoft.com/en-us/windows/win32/taskschd/security-contexts-for-running-tasks | Security Contexts for Tasks | 2026-12-04 | Yes | §2 batch logon privilege; no password for a non-administrator's own `S4U` entry |
| https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/log-on-as-a-batch-job | Log on as a batch job | 2026-12-04 | Yes | §2 client default (Administrators), automatic grant, domain policy blocks it |
| https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/schtasks-create | schtasks create | 2026-12-04 | Yes | §2 `/NP`; §3 an expired password stops the entry |
| https://learn.microsoft.com/en-us/windows/win32/taskschd/taskschedulerschema-exec-actiongroup-element | Exec (actionGroup) Element | 2026-12-04 | Yes | §4 the child elements of an `Exec` action; none for the output |
| https://learn.microsoft.com/en-us/windows/console/creation-of-a-console | Creation of a Console | 2026-12-04 | Yes | §1 a console process gets a console window; §4 GUI processes get no console |
| https://learn.microsoft.com/en-us/windows/terminal/faq | Windows Terminal FAQ | 2026-12-04 | Yes | §1 a new conhost window for a client without a terminal |
| https://learn.microsoft.com/en-us/windows/terminal/customize-settings/startup | Windows Terminal Startup Settings | 2026-12-04 | Yes | §7 the default terminal setting and its stated default |
| https://devblogs.microsoft.com/commandline/windows-terminal-as-your-default-command-line-experience/ | Windows Terminal as your default command line experience | 2026-12-04 | Yes | §7 definition of a default terminal |
| https://devblogs.microsoft.com/commandline/windows-terminal-is-now-the-default-in-windows-11/ | Windows Terminal is now the default in Windows 11 | 2026-12-04 | Yes | §7 Windows Terminal is the default on Windows 11, "Let Windows decide" |
| https://raw.githubusercontent.com/microsoft/terminal/main/doc/specs/%23492%20-%20Default%20Terminal/spec.md | Default Terminal Choice in Windows OS (design note) | 2026-12-04 | Yes | §7 the hand-off happens when the session is about to create a window |
| https://raw.githubusercontent.com/microsoft/terminal/main/src/host/ConsoleArguments.cpp | Console host arguments (source) | 2026-12-04 | Yes | §5 `--headless` exists in the source, with no documentation |
| https://learn.microsoft.com/en-us/windows/whats-new/deprecated-features | Deprecated features in the Windows client | 2026-12-04 | Yes | §6 VBScript is deprecated |
| https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_pwsh | about_Pwsh | 2026-12-04 | Yes | §6 `-WindowStyle` |
| https://packaging.python.org/en/latest/specifications/entry-points/ | Entry points specification | 2026-12-04 | Yes | §1 console scripts; §4 GUI scripts, standard streams, Windows only |
| https://packaging.python.org/en/latest/specifications/pyproject-toml/ | pyproject.toml specification | 2026-12-04 | Yes | §4 `[project.gui-scripts]` |
| https://flit.pypa.io/en/stable/pyproject_toml.html | flit: The pyproject.toml config file | 2026-12-04 | Yes | §4 flit supports `[project.gui-scripts]` |
| https://docs.astral.sh/uv/concepts/tools/ | uv: Tools | 2026-12-04 | Yes | §4 the page names no GUI entry points |
| https://raw.githubusercontent.com/astral-sh/uv/main/crates/uv-install-wheel/src/wheel.rs | uv: wheel installation (source) | 2026-12-04 | Yes | §4 GUI launcher, `pythonw.exe`, `<key>.exe` |
| https://raw.githubusercontent.com/astral-sh/uv/main/crates/uv-virtualenv/src/virtualenv.rs | uv: virtual environments (source) | 2026-12-04 | Yes | §4 `pythonw.exe` in the environment |
| https://raw.githubusercontent.com/astral-sh/uv/main/crates/uv-tool/src/lib.rs | uv: tools (source) | 2026-12-04 | Yes | §4 tool executables come from `RECORD`, GUI launchers included |
| https://raw.githubusercontent.com/astral-sh/uv/main/crates/uv-trampoline/src/bounce.rs | uv: launcher (source) | 2026-12-04 | Yes | §4 wait, exit code, message-only window |
| https://raw.githubusercontent.com/pypa/pip/main/src/pip/_internal/operations/install/wheel.py | pip: wheel installation (source) | 2026-12-04 | Yes | §4 pip writes GUI launchers with `{"gui": True}` |
| https://raw.githubusercontent.com/vsajip/simple_launcher/master/launcher.c | distlib launcher (source) | 2026-12-04 | Yes | §4 wait and exit code in GUI and console builds |
| https://docs.python.org/3/library/sys.html | CPython: sys (3.15) | 2026-12-04 | Yes | §4 `None` streams in Windows GUI apps and `pythonw` |
| https://docs.python.org/3/using/windows.html | CPython: Using Python on Windows (3.15) | 2026-12-04 | Yes | §6 `pythonw` avoids a console window |

## What no primary source says

- Whether the home folder (`%USERPROFILE%`), the environment, and the registry hive of the person are present in a run
  with the logon type `S4U`.
- Whether `schtasks /Create /XML` asks for a password when the XML names `S4U` for the account of the person; the
  remarks of `schtasks create` say "Schtasks always prompts for a password unless you provide one", while Security
  Contexts for Tasks says a non-administrator needs no password for an own `S4U` entry.
- Whether the Task Scheduler grants the batch logon right to a person who registers an `S4U` entry through
  `schtasks /XML` rather than through the wizard that the policy page names.
- What the default terminal hand-off does for a console created in a non-interactive desktop.
- Whether `pwsh -WindowStyle Hidden` shows a window for a moment before it hides it.
- What `print` does when `sys.stdout` is `None`; the documentation of `sys` says only that the streams can be `None`.
- That the value of `LastTaskResult` is the exit code of the program: the page says only "Gets the results that were
  returned the last time the registered task was run".
- Whether pipx exposes the GUI launchers of a package; pipx was not read for this note.
- No page of the uv documentation names GUI entry points; the behaviour above rests on the source of the main branch on
  2026-12-04, not on a documented promise.
