# Claude Code plugins — layout, marketplaces, hook environment, and skills (2026-11)

Point-in-time note. It records what the documentation of Claude Code, the changelog of the `anthropics/claude-code`
repository, and the documentation of uv, pipx, and the Python packaging specifications say about a Claude Code plugin
that carries one async `SessionEnd` hook running `ai-effort-ledger ingest` (ruling P2-15) and, in Phase 3, a skill.
It is the evidence for the three open choices of item A11: distribution, installation, and how the hook finds the
command `ai-effort-ledger`. Facts are the state on 2026-11-30, the date every source below was read; the pages change
with Claude Code releases, and this file is not updated. Sources are in the table at the end.

## Method

The pages were fetched as Markdown from `code.claude.com/docs/en/<page>.md` (the index `code.claude.com/docs/llms.txt`
lists them) and searched in full for each question; quotes are copied from those files. The plugin pages now live
under `plugins/`: `plugins-reference.md` redirects to `plugins/manifest-reference.md`. The changelog was searched for
`SessionEnd`, `async`, exec form, and `user_config`. uv, pipx, and packaging.python.org pages were fetched as HTML
and reduced to text. No plugin was installed, no marketplace was added, and no setting of Claude Code was read or
changed on the machine.

## 1. The plugin layout

The manifest is optional, and `name` is its only required field:

> The manifest is optional. Without it, Claude Code loads the components it finds in the standard layout.

> The table lists top-level keys in `plugin.json`. `name` is the only required key.

(manifest-reference.md)

Every other file sits at the plugin root, not inside `.claude-plugin/`: "Save the manifest at
`.claude-plugin/plugin.json` under the plugin root. Put every other plugin file at the plugin root, not inside
`.claude-plugin/`. That includes `skills/`, `commands/`, and `hooks/`." The default locations that matter here:

| Component | Default location | Contents (quoted) |
| :- | :- | :- |
| Manifest | `.claude-plugin/plugin.json` | "Plugin metadata and configuration. Optional" |
| Skills | `skills/` | "One `<name>/SKILL.md` per skill." |
| Hooks | `hooks/hooks.json` | "Hook configuration" |
| Executables | `bin/` | "Files here are on the Bash tool's `PATH` while the plugin is enabled, so Claude runs them as bare commands. claude.ai and Cowork don't install a plugin that has this directory" |

(manifest-reference.md › Standard layout)

Optional manifest fields used below: `version` ("Setting it keeps users on that version until you change it"),
`description`, `author` ("`name`, which is required, plus optional `email` and `url`"), `defaultEnabled` (default
`true`), `engines` (a range under `claude-code`, from v2.1.323), and `userConfig`. A plugin name must not pass as one
of Anthropic's: names that start with `claude-`, `anthropic-`, `anthropics-`, or `cc-plugin-` are an error. An
unrecognized top-level key "is stripped and the plugin loads"; `claude plugin validate` is "the authoritative check".

`hooks/hooks.json` has the shape of the `hooks` object of `settings.json`: "Save the plugin's hooks in
`hooks/hooks.json` at the plugin root, under a top-level `"hooks"` key, in the same shape as the `hooks` object in
`settings.json`." Plugin hooks register when a session loads the plugin: "A plugin's hooks don't wait for one of the
plugin's skills or commands to be used. Claude Code registers them when a session loads the plugin, and they fire on
their events from then on." (components.md › Hooks)

Path variables (manifest-reference.md › Environment variables):

| Variable | Resolves to (quoted) |
| :- | :- |
| `${CLAUDE_PLUGIN_ROOT}` | "Absolute path of the plugin's installed version" |
| `${CLAUDE_PLUGIN_DATA}` | "`~/.claude/plugins/data/<id>/`, created on first reference and kept across plugin updates" |
| `${CLAUDE_PROJECT_DIR}` | "The project root" |

"`${CLAUDE_PLUGIN_ROOT}` changes when the plugin updates, so don't write state there." By default "Claude Code
deletes the `${CLAUDE_PLUGIN_DATA}` directory when you uninstall the plugin from the last place it's installed." Hook
commands substitute `${...}` "Anywhere in `command` and `args`" and receive `CLAUDE_PLUGIN_ROOT`, `CLAUDE_PLUGIN_DATA`,
`CLAUDE_PROJECT_DIR`, and `CLAUDE_PLUGIN_OPTION_<KEY>` in their environment.

`userConfig` declares values that Claude Code asks the person for "so users don't edit `settings.json` themselves"
(fields `type`, `title`, `description` required; `default`, `required`, `sensitive`, and others optional). Where the
values go: "Non-sensitive values are saved under `pluginConfigs` in the user's `settings.json`. Sensitive values go to
the platform's secure credential store instead." How they reach a hook: "`${user_config.KEY}`: substituted in MCP
server config, LSP server config, exec-form hook `args`, and skill and agent content", and
"`CLAUDE_PLUGIN_OPTION_<KEY>`: exported to hook processes for every option". hooks.md adds that the substitution also
covers `command`: "Plugin hooks additionally substitute `${user_config.*}` values, in exec form only: the value is
substituted into `command` and into each `args` element as a plain string, so no shell re-parses it." A shell-form
plugin hook that names `${user_config.*}` "fails with an error instead of running" (since v2.1.207, changelog).
`claude plugin install` "never prompts for `userConfig` values"; it takes `--config KEY=VALUE` instead
(components.md › Ask the user for configuration values).

## 2. Marketplaces

A marketplace is "a directory or repository with a `.claude-plugin/marketplace.json` file that lists your plugins and
where to fetch each one" (create-marketplace.md). Required top-level fields: "`name`, `owner`, and `plugins` are
required"; `owner` needs `name`. Each plugin entry needs `name` and `source`; an entry also accepts every `plugin.json`
field except the directory listing fields. The marketplace `name` is what the person types after `@`, and "Each user
registers one marketplace per `name`" (marketplace-reference.md).

Plugin source types (marketplace-reference.md › Plugin sources): a relative path ("A directory inside the marketplace,
resolved from the marketplace root. Must start with `./`"), `github` (`repo`, `ref`, `sha`), `url` (`url`, `ref`,
`sha`), `git-subdir` (`url`, `path`, `ref`, `sha`), `npm`, `archive`, and `command`. For `ref` and `sha`: "`ref`: a
branch or tag. Defaults to the repository's default branch." and "`sha`: a full 40-character lowercase commit SHA.
When you set both `ref` and `sha`, Claude Code checks out `sha`." The page's own rule: "Use a relative path for a
plugin in a subdirectory of the marketplace repository itself. Use `git-subdir` for a subdirectory of some other
repository."

**One repository can hold the product, the plugin, and the marketplace.** publish.md › Publish through your own
marketplace: "You can keep the file in the plugin's own repository or in a separate one." and "To publish from the
plugin's own repository, save the marketplace file beside `plugin.json` in `.claude-plugin/`, with one entry whose
`source` is `"./"`, the repository root." marketplace-reference.md speaks of the same case: "A repository that is both
a project and a plugin often has submodules that only the project's build uses". A copied plugin takes only its own
folder: "Files outside the plugin directory aren't copied" (loading.md › In-place and copied plugins), so a plugin in a
subfolder does not carry the rest of the repository into the cache. A GitHub marketplace is cloned into
`~/.claude/plugins/marketplaces/<name>/`; `--sparse <paths...>` limits the checkout "to these directories".

**Install commands** (install.md, cli-reference.md):

| Step | In a session | In a shell |
| :- | :- | :- |
| Add a marketplace | `/plugin marketplace add owner/repo` | `claude plugin marketplace add owner/repo` |
| Pin a branch or tag | `owner/repo#v1.2.0` ("Add `#ref` to pin a branch or tag.") | the same; also `owner/repo@ref` |
| Install | `/plugin install <plugin>@<marketplace>` | `claude plugin install <plugin>@<marketplace>` (scope `user` by default) |
| Both at once | `/plugin install <plugin> --marketplace owner/repo` (v2.1.275) | `claude plugin install <plugin> --marketplace owner/repo` (v2.1.292) |
| Update | **Installed** tab › **Update now** | `claude plugin update <plugin>@<marketplace>` |

Both commands write Claude Code's settings. `claude plugin marketplace add` will "Add a marketplace … and declare it
in a settings file", `--scope` "Defaults to `user`". An install records the plugin in `enabledPlugins`: "User scope:
the plugin is enabled for you in every project on this machine. The entry goes in `enabledPlugins` in
`~/.claude/settings.json`." The one-step shell install declares a new marketplace "in your user settings even when
you pass `--scope project`". Removing a marketplace "uninstalls every plugin you installed from it and removes their
`enabledPlugins` entries from your settings files".

publish.md › Ship a plugin with your own tool names the pattern of a program that ships its own plugin: "If you
maintain a CLI or SDK, publish the plugin in a marketplace and have your installer or post-install message run or
print the two commands a user needs: `claude plugin marketplace add <source>`, then `claude plugin install
<name>@<marketplace>`."

**Versions and updates** (loading.md › Versions and updates; host-marketplace.md › Keep users up to date). The version
decides whether an update copies anything: "`claude plugin update` and background auto-update compute the version
again and don't replace the cached copy when it matches". Order: "The `version` field in the plugin's manifest comes
first", then the marketplace entry, then the source: for `github`, `url`, or `git-subdir` "The commit SHA of the
source, shortened to 12 characters"; for a "Relative path inside a Git-hosted marketplace" "The commit SHA of the
installed directory". So "a manifest that pins `"version": "1.0.0"` keeps every user on the cached copy until its
author changes the string, however many commits they push." Auto-update is "Off by default" for every third-party
marketplace, and `marketplace.json` "has no field to turn it on". To hold persons on one release: "`ref` and `sha` on
the plugin entry", "`#<ref>` on the add command", or "`<plugin>--v<version>` tags", which `claude plugin tag` creates.
A plugin loaded in place from a marketplace added from a local path "loads its current source files at every session
start, whatever its version string says". After an update in a running session, "hook commands … keep using the
previous version's path" until `/reload-plugins`.

Without a marketplace, a plugin loads for one session with `claude --plugin-dir <path>`, from the variable
`CLAUDE_CODE_PLUGIN_DIRS` (v2.1.280), or in every session from a folder under `~/.claude/skills/`: "Unless your
administrator has blocked skills-directory plugins, Claude Code loads each one when a session starts, with no flag and
no install step." (create.md › Make a plugin load in every session). Such a plugin has no update command: "To get
your next version they pull or download again." (publish.md)

## 3. Hook execution

**Shell.** A command hook runs in exec form when it has `args`, and in shell form otherwise (hooks.md › Exec form and
shell form):

> **Exec form** runs when `args` is present. Claude Code resolves `command` as an executable on `PATH` and spawns it
> directly with `args` as the argument vector. There is no shell […] No shell tokenization happens on any platform.

> **Shell form** runs when `args` is absent. The `command` string is passed to a shell: `sh -c` on macOS and Linux,
> Git Bash on Windows, or PowerShell when Git Bash isn't installed.

> On Windows, exec form requires `command` to resolve to a real executable such as a `.exe`. The `.cmd` and `.bat`
> shims […] are not executables and can't be spawned without a shell.

Exec form exists since v2.1.139 ("Added hook `args: string[]` field (exec form)", changelog). On Windows, substituted
paths keep native backslashes in exec form and use forward slashes in most other places (manifest-reference.md).

**Environment and `PATH`.** The hook inherits the environment of Claude Code:

> Handlers run in the current directory with Claude Code's environment.

> A hook process inherits the parent environment, apart from the `OTEL_*` exporter variables that Claude Code removes
> from every subprocess it spawns and, when `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` is set to `1`, the variables it strips.

(hooks.md › Hook handler fields; › Common input fields). So `PATH` is inherited, and its value is that of the process
that started Claude Code. What that process is depends on how the person starts Claude Code:

- Claude Desktop, Windows: "Desktop doesn't read PowerShell profiles, so set `PATH` in your user or system environment
  variables, then quit and reopen Desktop." Desktop on macOS and Linux: "When Desktop starts, it reads what your login
  shell exports, and it keeps those values until you quit." (desktop.md; the second quote is from the section on SSH
  commands)
- The VS Code extension "bundles a private copy of the CLI inside the extension directory for its own chat panel and
  does not add it to PATH" (troubleshoot-install.md); its setting `environmentVariables` sets variables "for the Claude
  process" (vs-code.md).

**`bin/` of a plugin.** components.md › Executables: "Files in `bin/` at the plugin root are on the `PATH` of the Bash
tool's shell while the plugin is enabled", the PowerShell tool finds them outside the sandbox, and "Plugin `bin/`
directories come after the user's own `PATH` entries, so a plugin can't shadow `git`, `ls`, or another system
command." security.md says the same: "Claude Code adds each enabled plugin's `bin/` directory to the `PATH` of the
Bash tool's shell". No page says that hook processes get it (see the last section). And "claude.ai and Cowork don't
install a plugin that has a top-level `bin/` directory"; host-marketplace.md advises: "Keep executables in another
directory, such as `scripts/`, and reference them as `${CLAUDE_PLUGIN_ROOT}/scripts/<name>` from your hooks".

**Timeouts, `async`, and the SessionEnd budget.** hooks.md › Common fields, `timeout`: "Claude Code doesn't enforce it
on a command hook you run with `async: true`. Defaults: 600 for `command` […] `SessionEnd` hooks share a 1.5-second
budget; if your settings set a longer per-hook `timeout`, Claude Code raises the budget to match, up to 60 seconds".
hooks.md › SessionEnd:

> **Per-hook `timeout`**: set `timeout` in that hook's configuration. The overall budget rises automatically to match
> the highest per-hook `timeout` in your settings files, up to 60 seconds. If you raise the budget this way, a hook
> without its own `timeout` still keeps the default. Timeouts set on plugin-provided hooks don't raise the budget.

> **`CLAUDE_CODE_SESSIONEND_HOOKS_TIMEOUT_MS`**: set this environment variable in milliseconds to override the budget
> explicitly.

SessionEnd fires on exit, `/clear`, and interactive `/resume` (reasons `clear`, `resume`, `logout`,
`prompt_input_exit`, `other`); it has no decision control. On `async` (hooks.md › Run hooks in the background): "This
field is only available on `type: "command"` hooks." and "Once an async hook is running in the background, Claude Code
doesn't enforce `timeout` on it." Teardown is documented for non-interactive runs only:

> In non-interactive mode with the `-p` flag, Claude Code kills any async hook still running at teardown and finalizes
> it with outcome `cancelled`
>
> If your hook's work must outlive a `claude -p` session, start a fully detached process from it

## 4. Where `uv tool install` and `pipx` put the command

uv (docs.astral.sh/uv/reference/storage): "The executable directory is used to store files that can be run by the
user, i.e., a directory that should be on the PATH." Its order is `$XDG_BIN_HOME`, `$XDG_DATA_HOME/../bin`,
`$HOME/.local/bin` on Unix, and `%XDG_BIN_HOME%`, `%XDG_DATA_HOME%\..\bin`, `%USERPROFILE%\.local\bin` on Windows. "By
default, tool executables are stored in the executable directory." `UV_TOOL_BIN_DIR` changes it, and `uv tool dir
--bin` shows it. docs.astral.sh/uv/concepts/tools: "Tool executables are symlinked into the executable directory on
Unix and copied on Windows." and "The executable directory must be in the PATH variable for tool executables to be
available from the shell. If it is not in the PATH, a warning will be displayed. The `uv tool update-shell` command can
be used to add the executable directory to the PATH in common shell configuration files."

pipx (pipx.pypa.io/stable/reference/environment-variables): `PIPX_BIN_DIR`, "Directory for application entry-point
symlinks. Default: `~/.local/bin`." On Windows, `pipx ensurepath` "adds both that directory and
`%USERPROFILE%\.local\bin` to your search path" (how-to/install-pipx).

Packaging (packaging.python.org, Entry points specification): "console_scripts are wrapped in a console executable".
So on Windows the installed `ai-effort-ledger` is an executable, which exec form accepts.

Claude Code's own native installer uses the same folder: "the installer places `claude` at `~/.local/bin/claude` on
macOS/Linux or `%USERPROFILE%\.local\bin\claude.exe` on Windows", and when that folder is missing from `PATH` it
reports "Native installation exists but ~/.local/bin is not in your PATH." and "doesn't change PATH itself"
(troubleshoot-install.md › Verify your PATH). **(Inferred)** A person who starts the natively installed `claude` by its
bare name from a terminal has the default executable folder of uv and pipx on `PATH`; no page states it for Claude
Desktop, the VS Code extension, or a person who installed Claude Code another way.

## 5. Skills inside a plugin

A skill is `skills/<name>/SKILL.md`: YAML frontmatter between `---` lines, then Markdown instructions. "All fields are
optional. Only `description` is recommended so Claude knows when to use the skill." (skills.md › Frontmatter
reference). In a plugin, "`/<plugin>:<directory>`, so `skills/review/SKILL.md` in `my-plugin` is `/my-plugin:review`"
(components.md › Skills).

Invocation: "By default, both you and Claude can invoke any skill." Two fields restrict it:

| Frontmatter | You can invoke | Claude can invoke | When loaded into context |
| :- | :- | :- | :- |
| (default) | Yes | Yes | Description in context, full skill loads when invoked |
| `disable-model-invocation: true` | Yes | Not on its own | Description not in context, full skill loads when invoked |
| `user-invocable: false` | No | Yes | Description in context, full skill loads when invoked |

(skills.md › Control who invokes a skill). Other fields of use for a skill that proposes price rows: `argument-hint`,
`allowed-tools` ("Tools Claude can use without asking permission during the turn that invokes this skill"), and the
`` !`<command>` `` syntax, which "runs shell commands before the skill content is sent to Claude". Skill content
substitutes `${CLAUDE_PLUGIN_ROOT}` and non-sensitive `${user_config.KEY}` values (manifest-reference.md). A
`CLAUDE.md` at the plugin root "isn't loaded as context".

## 6. Plugins and the settings of the person; managed restrictions

No page says that a plugin must not change the settings of the person. The pages say which commands of Claude Code
write those settings: `marketplace add` and `install` (section 2), the `userConfig` dialog and `--config` (section 1,
`pluginConfigs` in the person's `settings.json`), and the auto-update toggle (`autoUpdate` in
`known_marketplaces.json`, and in `extraKnownMarketplaces` when settings declare the marketplace).

Managed settings that stop the plugin or its hook (org.md › Control matrix; settings-reference.md):

- `strictKnownMarketplaces` (allowlist) and `blockedMarketplaces` (blocklist) of marketplace sources; they "apply
  before anything downloads and again at session start". An allowlist without `{ "source": "skills-dir" }` also stops
  plugins under `~/.claude/skills/`.
- `allowManagedHooksOnly`: "Your user, project, local, and plugin hooks are blocked. Hooks from plugins force-enabled
  in managed settings `enabledPlugins` are exempt" (hooks.md).
- `strictPluginOnlyCustomization`: "Blocks skills, agents, hooks, and MCP servers from user and project sources. It
  also stops skills-directory plugins loading." It "Doesn't restrict which plugins users install".
- `disableSideloadFlags`: rejects `--plugin-dir`, `--plugin-url`, and folders named in `CLAUDE_CODE_PLUGIN_DIRS`.
- `enabledPlugins`: "`true` force-enables, `false` blocks at every scope and hides the plugin".
- `disableAllHooks`: at the managed level it also disables managed hooks; set by the person it turns off the person's
  hooks (hooks.md › Disable or remove hooks).

## 7. Analysis of the three A11 choices

Facts the analysis rests on, from the sections above: one async command hook at `SessionEnd`; the scheduled ingestion
stays as the net for crashes (P2-15); `ingest` without `--store` uses the store of the machine (command-line.md);
product.md › Non-goals: "No change to what another program owns: the ledger shows and advises, the person changes
settings of agent tools"; ingestion.md keeps the same line for cron, whose table "is one shared file": setup "shows the
line to add".

### Choice 1: distribution

Options:

- **D1: a separate marketplace repository.** Its entry points at this repository with a `github` or `git-subdir`
  source and `ref` plus `sha` at a release tag.
- **D2: this repository as its own marketplace.** `.claude-plugin/marketplace.json` at the root, the plugin in a
  subfolder such as `plugin/`. The entry is either a relative path `./plugin` (D2a) or a `git-subdir` source of this
  repository with `ref` and `sha` at the release tag (D2b).
- **D3: no marketplace.** The person copies the plugin folder under `~/.claude/skills/`, or names it in
  `CLAUDE_CODE_PLUGIN_DIRS`.

| Case | D1 | D2a | D2b | D3 |
| :- | :- | :- | :- | :- |
| A release of the package and the plugin | Two repositories, two commits | One tag | One tag, then a commit that moves the entry's `ref` and `sha` | One tag; the person copies again |
| A commit on the default branch between releases | Not seen | Seen at the next copy unless `version` alone gates it: a plugin file changed without a `version` change reaches a person who updates later | Not seen | Seen if the person copies |
| The person updates | `claude plugin update` | `claude plugin update` | `claude plugin update` | No command |
| Hook and command of the same release | Only by discipline | Only when `version` follows releases | Yes, the tag is the release | Only by discipline |
| Size of the clone | Small | Whole repository, unless `--sparse .claude-plugin plugin` | Whole repository for the catalog; the plugin by sparse checkout | — |
| Pinning with `#v<x>` on the add command | Possible | Possible, but the next release needs a new add; removing the marketplace deletes the plugin's data and options | Not needed | — |
| Documented for the plugin's own repository | Yes ("or in a separate one") | Yes (`"source": "./"` example) | Not stated: the page advises a relative path for the marketplace's own repository | Yes |
| Managed allowlist | Needs the marketplace's source | Needs this repository's source | Same as D2a | Needs `skills-dir`; blocked by `strictPluginOnlyCustomization` |

### Choice 2: installation

Options:

- **I1: the person installs.** Setup and the README show the commands, with the tag of the installed release, such as
  `claude plugin install ai-effort-ledger --marketplace owner/ai-effort-ledger` (v2.1.292) or the two-step form.
- **I2: setup installs, after consent.** Setup runs `claude plugin marketplace add` and `claude plugin install`.
- **I3: setup copies the plugin folder** under `~/.claude/skills/`.

| Case | I1 | I2 | I3 |
| :- | :- | :- | :- |
| Non-goals ("the person changes settings of agent tools") | Kept | Not kept: both commands write `~/.claude/settings.json` (`extraKnownMarketplaces`, `enabledPlugins`) | No setting written, but files written in Claude Code's folder |
| The cron precedent (a shared file: setup shows the line) | Same pattern | Opposite | Opposite |
| Documented pattern | "run or print the two commands" | "run or print the two commands" | "they move the plugin directory … under `~/.claude/skills/`" |
| Setup runs from a hook and cannot ask | Shows only | Must skip | Must skip |
| `claude` is not on `PATH` (VS Code extension only) | The person uses `/plugin` in a session | Fails | Works |
| Updates | `claude plugin update` | Same | Setup copies again |
| Uninstall | `claude plugin uninstall` | Same | The person deletes the folder |

### Choice 3: how the hook finds `ai-effort-ledger`

Options:

- **F1: `PATH`.** Exec form: `"command": "ai-effort-ledger"`, `"args": ["ingest"]`.
- **F2: `PATH` by default, an absolute path when the person sets one.** A `userConfig` option, such as
  `ledger_command` of type `string` with `default` `ai-effort-ledger`, and exec form with `"command":
  "${user_config.ledger_command}"`. Setup shows the absolute path of the installed command (it resolves it already for
  the scheduled ingestion) and the `--config ledger_command=<path>` argument or `/plugin configure`. Claude Code writes
  the value under `pluginConfigs` in the person's `settings.json` when the person runs the command.
- **F3: an absolute path in a file of the ledger.** Setup writes it in the machine-local data folder; a script in the
  plugin reads it and starts the command.
- **F4: an absolute path in `${CLAUDE_PLUGIN_DATA}`**, written by setup.
- **F5: the plugin's `bin/`.**

| Case | F1 | F2 | F3 | F4 | F5 |
| :- | :- | :- | :- | :- | :- |
| `claude` started from a terminal, default uv or pipx folder on `PATH` | Works | Works | Works | Works | Not documented for hooks |
| Claude Desktop, Windows: `PATH` from user or system variables | Works if the folder is in them | Works with the absolute path | Works | Works | — |
| Claude Desktop, macOS: `PATH` from the login shell | Works if the login shell exports it | Works with the absolute path | Works | Works | — |
| VS Code extension: its own environment | Unknown | Works with the absolute path | Works | Works | — |
| The folder is not on `PATH` (uv warned, the person did not fix it) | Hook fails; the scheduled ingestion catches up | Works with the absolute path | Works | Works | — |
| `UV_TOOL_BIN_DIR` or `PIPX_BIN_DIR` elsewhere | Works if on `PATH` | Works with the absolute path | Works | Works | — |
| Windows: exec form needs a real executable | The console executable qualifies | Same | The script needs an interpreter or a shell; Git Bash or PowerShell depends on the machine | Same as F3 | — |
| Changes to what another program owns | None | Claude Code writes `pluginConfigs` on the person's command | None | Setup writes in Claude Code's folder; uninstall deletes it | None |
| The command moves (reinstall elsewhere) | Follows `PATH` | The person sets the path again | Setup writes again | Setup writes again | — |
| claude.ai and Cowork accept the plugin | Yes | Yes | Yes | Yes | No (top-level `bin/`) |

### Consequence for P2-15

A plugin hook cannot raise the SessionEnd budget of 1.5 seconds ("Timeouts set on plugin-provided hooks don't raise
the budget"); only `CLAUDE_CODE_SESSIONEND_HOOKS_TIMEOUT_MS`, set by the person, does. So the hook must be async, as
P2-15 rules. Whether an async hook outlives the end of an interactive session is not documented; for `-p` runs it is
killed at teardown, and the docs advise "a fully detached process". **(Inferred)** The ingestion started by the hook
should detach itself from the hook process, or the hook should start a detached process; with F1 or F2 the first keeps
exec form and needs no script in the plugin.

## 8. Recommendation of this note

- **Distribution: D2b, this repository as its own marketplace.** `.claude-plugin/marketplace.json` at the root, the
  plugin in `plugin/`, its entry pinned with `ref` and `sha` to the release tag, and `version` in `plugin.json` equal
  to the release. Reason: one tag releases the command and the hook that calls it, persons update with `claude plugin
  update`, and no commit between releases reaches them. If a test shows that a `git-subdir` source of the
  marketplace's own repository does not install, D2a with `version` bumped only at a release is the fallback.
- **Installation: I1, the person installs.** Setup shows the commands with the installed release's tag and does not
  run them. Reason: both commands write `~/.claude/settings.json`, a file Claude Code owns and shares with the person,
  so running them breaks the Non-goal; the documentation names "print the two commands" as a pattern, and setup
  already shows a cron line for the same reason.
- **Finding the command: F2, `PATH` by default and an absolute path when the person sets one**, through one
  `userConfig` option substituted into the exec-form `command`. Reason: it works with no step where the folder of uv
  or pipx is on `PATH` (the common terminal case), and it covers Claude Desktop, the VS Code extension, and a moved
  folder with a value that the person sets and Claude Code writes. F3 and F4 need a script or a write in Claude Code's
  folder; F5 is not documented for hooks and stops claude.ai and Cowork from installing the plugin.

New terms for a spec (plugin, marketplace, skill) need glossary entries first (CLAUDE.md › Language and terms).

## Sources

| URL | Title | Date read | Primary | What it settles |
| :- | :- | :- | :- | :- |
| https://code.claude.com/docs/llms.txt | Documentation index | 2026-11-30 | Yes | Method: the page list and the `plugins/` paths |
| https://code.claude.com/docs/en/plugins/manifest-reference.md | Plugin manifest reference (`plugins-reference.md` redirects here) | 2026-11-30 | Yes | Q1 fields, standard layout, `bin/`, path variables, `userConfig` storage and substitution; Q5 skill content substitution |
| https://code.claude.com/docs/en/plugins/components.md | Add components to a plugin | 2026-11-30 | Yes | Q1 hooks file and registration; Q3 `bin/` on the Bash tool's `PATH`, "come after the user's own `PATH` entries"; Q5 skill command names |
| https://code.claude.com/docs/en/plugins/create.md | Create a Claude Code plugin | 2026-11-30 | Yes | Q2 skills-directory plugins, `CLAUDE_CODE_PLUGIN_DIRS` |
| https://code.claude.com/docs/en/plugins/create-marketplace.md | Create a marketplace | 2026-11-30 | Yes | Q2 marketplace definition |
| https://code.claude.com/docs/en/plugins/marketplace-reference.md | Marketplace reference | 2026-11-30 | Yes | Q2 `marketplace.json` fields, plugin sources, `ref` and `sha`, marketplace sources, "both a project and a plugin" |
| https://code.claude.com/docs/en/plugins/host-marketplace.md | Host and maintain a marketplace | 2026-11-30 | Yes | Q2 auto-update off, release a version, hold persons on one version; Q3 `bin/` rejected by claude.ai |
| https://code.claude.com/docs/en/plugins/publish.md | Publish and distribute a plugin | 2026-11-30 | Yes | Q2 marketplace in the plugin's own repository, "run or print the two commands", sharing without a marketplace |
| https://code.claude.com/docs/en/plugins/install.md | Install and manage plugins | 2026-11-30 | Yes | Q2 install commands, scopes and `enabledPlugins`, `#ref`, updates, marketplace removal |
| https://code.claude.com/docs/en/plugins/cli-reference.md | Plugin commands reference | 2026-11-30 | Yes | Q2 `plugin install` flags, `marketplace add` writes a settings file, `plugin tag`, session-only flags |
| https://code.claude.com/docs/en/plugins/loading.md | Plugin loading reference | 2026-11-30 | Yes | Q2 cache paths, copied plugins, version computation, auto-update, mid-session updates |
| https://code.claude.com/docs/en/plugins/security.md | Plugin security and trust | 2026-11-30 | Yes | Q3 `bin/` on the Bash tool's `PATH`; Q6 controls list |
| https://code.claude.com/docs/en/plugins/org.md | Manage Claude Code plugins for your organization | 2026-11-30 | Yes | Q6 control matrix, skills-directory plugins under an allowlist |
| https://code.claude.com/docs/en/hooks.md | Hooks reference | 2026-11-30 | Yes | Q3 exec and shell form, environment, `timeout`, SessionEnd budget, `async`, teardown in `-p`; Q6 `allowManagedHooksOnly`, `disableAllHooks` |
| https://code.claude.com/docs/en/settings-reference.md | Settings reference | 2026-11-30 | Yes | Q6 what runs under `allowManagedHooksOnly` |
| https://code.claude.com/docs/en/skills.md | Extend Claude with skills | 2026-11-30 | Yes | Q5 frontmatter, invocation control, dynamic context |
| https://code.claude.com/docs/en/troubleshoot-install.md | Troubleshoot installation | 2026-11-30 | Yes | Q4 native install folder `~/.local/bin`; VS Code extension adds nothing to `PATH` |
| https://code.claude.com/docs/en/setup.md | Set up Claude Code | 2026-11-30 | Yes | Q4 the launcher at `~/.local/bin/claude` |
| https://code.claude.com/docs/en/desktop.md | Claude Desktop | 2026-11-30 | Yes | Q3 `PATH` of Desktop on Windows and from the login shell on macOS and Linux |
| https://code.claude.com/docs/en/vs-code.md | VS Code extension | 2026-11-30 | Yes | Q3 `environmentVariables`; the extension adds nothing to `PATH` |
| https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md | Claude Code changelog | 2026-11-30 | Yes | Q3 exec form since 2.1.139; Q1 shell-form `${user_config.*}` rejected since 2.1.207; no entry on async hooks at the end of a session |
| https://docs.astral.sh/uv/reference/storage/ | uv: Storage | 2026-11-30 | Yes | Q4 executable folder order on Unix and Windows, `UV_TOOL_BIN_DIR` |
| https://docs.astral.sh/uv/concepts/tools/ | uv: Tools | 2026-11-30 | Yes | Q4 copied on Windows, the folder must be on `PATH`, `uv tool update-shell` |
| https://pipx.pypa.io/stable/reference/environment-variables.html | pipx: Environment variables | 2026-11-30 | Yes | Q4 `PIPX_BIN_DIR` default `~/.local/bin` |
| https://pipx.pypa.io/stable/how-to/install-pipx.html | pipx: Install pipx | 2026-11-30 | Yes | Q4 `ensurepath` adds `%USERPROFILE%\.local\bin` on Windows |
| https://packaging.python.org/en/latest/specifications/entry-points/ | Entry points specification | 2026-11-30 | Yes | Q4 console scripts wrapped in a console executable on Windows |

## What no primary source says

- Whether a hook process receives the plugin's `bin/` on its `PATH`: every page names only the Bash tool's shell and,
  outside the sandbox, the PowerShell tool.
- Whether an async `SessionEnd` command hook keeps running, or is killed, when an interactive session ends by exit,
  `/clear`, or `/resume`; the docs describe teardown only for `-p` runs.
- Whether a `git-subdir` plugin source may name the marketplace's own repository; the reference advises a relative
  path for that case and does not forbid it.
- Whether the `default` of a `userConfig` option is substituted into an exec-form hook `command` when the person sets
  no value; the field is described only as the "Value used when the user provides nothing".
- What `PATH` the VS Code extension gives the Claude Code process it starts, beyond its `environmentVariables`
  setting.
- Whether pipx on Windows copies the console executable or links it; its pages describe "entry-point symlinks" and
  the Windows folder, not the file kind.
- Whether re-running `claude plugin marketplace add` with a new `#ref` for a marketplace already added changes the
  pinned ref; the reference shows only the message "Marketplace … already on disk".
