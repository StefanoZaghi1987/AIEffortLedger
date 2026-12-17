# Code checks through `uvx` — research of December 2026

Point-in-time research that runs four code-check tools once, each with its own defaults, on a copy of the tree at
`80ee9d4` (2026-12-17): `pyright`, `mypy`, `ruff`, and `coverage`. It is the experiment that
[lint-tool-2026-11.md](lint-tool-2026-11.md) left open: that note compared the tools on their documentation and the
project chose the checker of the standard library; this one reads the tools on the code. Facts are the state of that
day and change with the releases of the tools; this file is not updated. Nothing entered the repository, its
environment, or its workflow: a tool is adopted only by a new decision of the owner, and the verdicts below are
proposals.

## Method

- The copy: `git archive 80ee9d4`, unpacked outside the repository (708 files, no `.git`), with its own virtual
  environment on CPython 3.12.11 and the package in editable mode, installed offline.
- The baseline, on that environment: 1127 tests OK in 197.3 s; `python -I tests/style.py` exits 0.
- Each tool ran from the folder of the copy, through `uvx`, with no virtual environment active. Every tool has its
  own environment, which `uvx` made on CPython 3.13.5: the figures of the four tools are of 3.13.5, and none was
  given the interpreter of the copy (`--pythonpath` of pyright and `--python-executable` of mypy were not run).
- No section of a tool is in the copy: `pyright` and `mypy` ran in their basic mode, `ruff` with its default rules
  (407 rules under 40 prefixes, a line of 88 columns), `coverage` with `--branch`.
- `pyright` ran with `PYRIGHT_PYTHON_GLOBAL_NODE=1`: its wrapper used the `node` already on the machine (v24.14.1)
  and downloaded no copy of Node.
- The whole output stayed in the folder of the copy and left with it. Each finding was read on the copy and classed
  in one of three: a defect (a code wrong on a path that a run reaches), a false positive with its cause, or a
  finding of style.

## Versions and forms

| Tool | Version | Form | Exit | Run time | Result |
|---|---|---|---|---|---|
| pyright | 1.1.414 | `uvx pyright src tests` | 1 | 10.9 s | 255 findings in 37 files |
| mypy | 2.5.0, compiled | `uvx mypy src` | 1 | 5.6 s | 110 findings in 21 files |
| ruff | 0.17.8 | `uvx ruff check src tests prototype` | 1 | 2.3 s | 274 findings in 63 files |
| coverage | 7.18.0 | `uvx --with-editable <the copy> coverage run --branch -m unittest discover -s tests` | 0 | 199.5 s | 1127 tests OK |
| coverage | 7.18.0 | `uvx coverage report -m` | 0 | 5.5 s | 96 rows |

The forms ran as the table writes them, with `--offline` after the first run had warmed the cache of `uvx`. Of the 274
findings of `ruff`, 84 are repaired by `--fix` and 127 more need `--fix --unsafe-fixes`.

## Findings by rule

### pyright

| Rule | Total | `src` | `tests` |
|---|---|---|---|
| reportArgumentType | 117 | 62 | 55 |
| reportOptionalMemberAccess | 39 | 7 | 32 |
| reportOptionalSubscript | 36 | 11 | 25 |
| reportPossiblyUnboundVariable | 24 | 15 | 9 |
| reportAttributeAccessIssue | 16 | 7 | 9 |
| reportReturnType | 6 | 6 | 0 |
| reportOperatorIssue | 4 | 4 | 0 |
| reportCallIssue | 2 | 2 | 0 |
| reportIncompatibleMethodOverride | 2 | 2 | 0 |
| reportIndexIssue | 2 | 2 | 0 |
| reportOptionalCall | 2 | 0 | 2 |
| reportOptionalOperand | 2 | 2 | 0 |
| reportAssignmentType | 1 | 0 | 1 |
| reportFunctionMemberAccess | 1 | 0 | 1 |
| reportMissingModuleSource (the one warning) | 1 | 1 | 0 |
| Total | 255 | 121 | 134 |

The files the most cited: `tests/test_cli.py` 28, `src/ai_effort_ledger/index.py` 24, `tests/test_setup.py` 19,
`tests/test_declared.py` 18, `src/ai_effort_ledger/attribution/split.py` 17.

### mypy

| Code | Count | Code | Count |
|---|---|---|---|
| arg-type | 42 | dict-item | 4 |
| attr-defined | 20 | union-attr | 4 |
| assignment | 15 | import-untyped | 1 |
| index | 8 | list-item | 1 |
| operator | 6 | misc | 1 |
| return-value | 6 | override | 1 |
| | | var-annotated | 1 |

The files the most cited: `src/ai_effort_ledger/cli/store_actions.py` 19, `src/ai_effort_ledger/attribution/split.py`
18, `src/ai_effort_ledger/index.py` 15.

### ruff

| Rule | Name | Count | Fix |
|---|---|---|---|
| ISC004 | implicit-string-concatenation-in-collection-literal | 72 | none |
| SIM117 | multiple-with-statements | 35 | sometimes |
| I001 | unsorted-imports | 35 | yes |
| RUF059 | unused-unpacked-variable | 24 | none |
| UP017 | datetime-timezone-utc | 19 | yes |
| C408 | unnecessary-collection-call | 11 | none |
| B023 | function-uses-loop-variable | 10 | none |
| F401 | unused-import | 9 | sometimes |
| UP012 | unnecessary-encode-utf8 | 6 | yes |
| RUF022 | unsorted-dunder-all | 6 | yes |
| F402 | import-shadowed-by-loop-var | 4 | none |
| F841 | unused-variable | 4 | none |
| PIE810 | multiple-starts-ends-with | 4 | none |
| RUF007 | zip-instead-of-pairwise | 4 | none |
| FLY002 | unnecessary-str-join | 3 | none |
| PYI034 | non-self-return-type | 3 | none |
| RUF015 | unnecessary-iterable-allocation-for-first-element | 3 | none |
| SIM102 | collapsible-if | 3 | none |
| UP033 | lru-cache-with-maxsize-none | 3 | yes |
| FURB188 | slice-to-remove-prefix-or-suffix | 2 | yes |
| RUF100 | unused-suppression-comment | 2 | yes |
| UP031 | printf-string-formatting | 2 | none |
| BLE001 | catch-exception-or-base-exception | 1 | none |
| F541 | f-string-missing-placeholders | 1 | yes |
| FURB162 | fromisoformat-replace-z | 1 | none |
| FURB192 | sorted-min-max | 1 | none |
| PLC0206 | dict-index-missing-items | 1 | none |
| PYI041 | redundant-numeric-union | 1 | yes |
| SIM103 | needless-bool | 1 | none |
| SIM115 | open-file-without-context-manager | 1 | none |
| UP007 | non-pep604-annotation-union | 1 | none |
| UP037 | quoted-annotation | 1 | yes |
| Total | 32 rules | 274 | |

By folder: `src` 51, `tests` 211, `prototype` 12. The note of November read the defaults of 0.17.5 as "F, E, B, UP,
RUF"; the defaults of 0.17.8 are wider, and five rules of style give 185 of the 274 findings: ISC004 72, SIM117 35,
I001 35, RUF059 24, UP017 19.

The column Fix is the one that `ruff --statistics` prints: `yes` when `--fix` repairs each finding of the rule,
`sometimes` when it repairs part of them, `none` when it repairs none of them in that way. It does not count
the fixes that need `--unsafe-fixes`: the four F841, printed `none`, are repaired by that option alone (the
output in JSON of the tool says it), and 127 fixes of the whole run need it.

## Coverage by module

`coverage run --branch` over the whole suite, with `src` and `tests` measured. A percent counts the statements and the
branches together, as Coverage.py does.

| Module of the package | Files | Stmts | Lines missed | Branches | Partial | Lines covered | Branches covered | Cover |
|---|---|---|---|---|---|---|---|---|
| (the root: days, events, index, declared, selection, setup, language) | 8 | 1163 | 31 | 320 | 21 | 97.3 % | 93.4 % | 96 % |
| adapters | 11 | 1188 | 18 | 528 | 40 | 98.5 % | 92.4 % | 97 % |
| attribution | 5 | 532 | 6 | 194 | 14 | 98.9 % | 92.8 % | 97 % |
| cli | 8 | 1800 | 26 | 540 | 27 | 98.6 % | 95.0 % | 98 % |
| configuration | 6 | 577 | 26 | 170 | 20 | 95.5 % | 88.2 % | 94 % |
| ingestion | 3 | 315 | 4 | 108 | 7 | 98.7 % | 93.5 % | 97 % |
| metrics | 5 | 382 | 2 | 132 | 3 | 99.5 % | 97.7 % | 99 % |
| platform | 9 | 601 | 46 | 172 | 21 | 92.3 % | 87.8 % | 91 % |
| reports | 5 | 619 | 0 | 216 | 2 | 100.0 % | 99.1 % | 100 % |
| repository | 3 | 478 | 50 | 236 | 49 | 89.5 % | 79.2 % | 86 % |
| store | 4 | 228 | 2 | 54 | 2 | 99.1 % | 96.3 % | 99 % |
| `src` whole | 67 | 7883 | 211 | 2670 | 206 | 97.3 % | 92.3 % | 96 % |
| `tests` whole | 29 | 15060 | 86 | 1410 | 76 | 99.4 % | 94.6 % | 99 % |

The files under 90 %: `repository/objects.py` 81 %, `platform/identity.py` 67 %, `platform/zones.py` 76 %,
`adapters/claude_code/size.py` 89 %.

## The classes

| Tool | Findings | Defect | False positive | Style | `src` | `tests` | `prototype` |
|---|---|---|---|---|---|---|---|
| pyright | 255 | 0 | 80 | 175 | 121 | 134 | 0 |
| mypy | 110 | 0 | 40 | 70 | 110 | 0 | 0 |
| ruff | 274 | 0 | 12 | 262 | 51 | 211 | 12 |
| All | 639 | 0 | 132 | 507 | 282 | 345 | 12 |

None of the three checkers names a defect. Four findings on one subject are classed here and not by the first reading:
the four on a work item with no project (`cli/report_actions.py:381` and `reports/documents.py:311`, by pyright and by
mypy) are false positives, for the cause that the last section gives.

The false positives by cause:

| Cause | pyright | mypy | ruff | Examples |
|---|---|---|---|---|
| a platform (the import under `if _WINDOWS`, `fcntl`, `os.getuid`) | 19 | 3 | — | `platform/lock.py:108-118`, `cli/__init__.py:457-464` |
| the attributes of a `Decoded` present by its `state` | 14 | 9 | — | `index.py:746`, `:756` |
| a boolean variable that carries the narrowing | 11 | 4 | — | `events.py:347`, `index.py:706`, `metrics/agent.py:242` |
| a stub of the standard library wider than the runtime | 10 | 6 | — | `cli/arguments.py:217`, `:641`, `days.py:286` |
| the guard in another function, holding at the call | 7 | 7 | — | `mapping.py:332`, `entry_actions.py:692`, `days.py:123` |
| a test of membership that carries the narrowing | 7 | 5 | — | `index.py:370`, `:484`, `selection.py:225` |
| a work item always belongs to one project: a type wider than the rule | 2 | 2 | — | `cli/report_actions.py:381`, `reports/documents.py:311` |
| a test double in place of a type | 3 | — | — | `tests/test_index.py:1014`, `tests/test_ingestion.py:1052` |
| a subscript whose narrowing is not kept | 2 | 1 | — | `cli/arguments.py:362`, `tests/style.py:390` |
| the package `tzdata` without stubs or `py.typed` | 1 | 1 | — | `days.py:10` |
| one each: `hasattr`, the parts of a tuple, `sys._base_executable`, a value of an `Event` | 4 | 2 | — | `cli/__init__.py:382`, `split.py:441`, `metrics/agent.py:139` |
| a closure consumed inside its iteration (B023) | — | — | 10 | `ingestion/run.py:194`, `tests/test_cli.py:6646` |
| one each, of ruff: a catch-all of a test, a handle closed by `addCleanup` | — | — | 2 | `tests/test_cli.py:6912`, `tests/test_frozen_files.py:878` |

The findings of style by cause:

| Cause | pyright | mypy | ruff | Examples |
|---|---|---|---|---|
| a rule of style of ruff (29 rules) | — | — | 262 | ISC004 72, SIM117 35, I001 35, RUF059 24, UP017 19 |
| a test without `assertIsNotNone` where the None is the error path | 70 | — | — | `tests/test_cli.py:684`, `tests/test_setup.py:262` |
| the invariance of `list` or `Mapping` | 31 | 15 | — | `attribution/split.py:301`, `:335`, `tests/test_declared.py:272` |
| an annotation to widen or to narrow | 29 | 12 | — | `mapping.py:264`, `cli/arguments.py:575`, `:633` |
| a name reused for two types | 2 | 22 | — | `cli/arguments.py:645`, `:995`, `cli/store_actions.py:345-365` |
| `**dict[str, object]` into a dataclass | 11 | 3 | — | `configuration/person.py:233`, `tests/test_setup.py:156` |
| a dict built step by step | 8 | 9 | — | `reports/documents.py:219-276`, `cli/setup_actions.py:122` |
| an attribute set outside the class | 8 | 3 | — | `cli/arguments.py:401`, `cli/output.py:189` |
| a value assigned under a condition in a helper of the tests | 9 | — | — | `tests/test_reports_output.py:178-190` |
| a `.get()` with a key that may be None (safe at runtime) | 6 | 6 | — | `completeness.py:86`, `mapping.py:283`, `ingestion/run.py:210` |
| a dead path of a test | 1 | — | — | `tests/test_cli.py:331` |

A file is named from its folder under `src/ai_effort_ledger/` or from `tests/`.

## The lines and the branches that the suite does not cover

The three groups where they matter: ingestion, the adapter, the reports. Each item is a line never run (a number; two
or three on one row) or an arc never taken (`N->M`, from the condition at line N to line M), named by module and by
function, with what a test would need; a heading gives the items of its table. The lines are those of the copy at
`80ee9d4`.

**`ingestion/run.py`** (5 items)

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `_new_by_session` | 319->317 | a kept event whose `tool` or `session_id` is None (it counts for no folder) | an event without `tool` or without `session_id` among the kept events of one ingestion |
| `_recorded_folders` | 347 | the `continue` of a file that is None | a session without a main file (subagents alone), among the sessions that gave no event with a `cwd` |
| `_recorded_folders` | 350->345 | a file read to its end without a record that holds a `cwd` | a session file whose records hold no `cwd` |
| `_recorded_folders` | 353-354 | a line that is not JSON before the first record with a `cwd` | a session file whose first line is broken and whose second holds a `cwd` |
| `_recorded_folders` | 356->350 | a record whose `cwd` is not a non-empty text, before a good one | a session file whose first record holds `"cwd": ""` |

**`ingestion/state.py`** (3 items)

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `SourcesState.load` | 65 | a file whose JSON is not an object | a `sources.json` that holds `[]` or a text |
| `_files` | 224->223 | an item of `files` of another shape | a `files` entry that is a pair with a text (`["a", 1]`) or three numbers |
| `_held_back` | 237->236 | an item of `held_back` that is not a list | a `held_back` entry that is a text |

`_recorded_folders` runs only for a session that gave no event with a `cwd`: the suite reaches it, never with a file
that lacks a `cwd`.

**The adapter, `adapters/claude_code/`** (40 items)

`completeness.py` (7 items):

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `_is_complete` | 70 | the completeness of a request of permission: its result in `facts.results` | an incomplete reading that holds a `decision_request` of kind `permission` |
| `_response_is_complete` | 84->86 | an `agent_output` with neither `native_id` nor a text `event_uid` | a record of the model without `uuid` and without `event_uid` in an incomplete reading |
| `_facts_of` | 111->113 | a row at a line not above the last line known for its file | rows out of order: the reading gives them in order (an invariant; only a sequence built by hand) |
| `_facts_of` | 117->119 | a `toolUseResult` object that holds no `agentId` text | a result of the main agent whose `toolUseResult` has no `agentId` |
| `_facts_of` | 124->120 | a block of a provider tool whose `id` is not a text | a `server_tool_use` block without `id` |
| `_facts_of` | 128->120 | a `tool_result` block whose `tool_use_id` is not a text | a `tool_result` block without `tool_use_id` |
| `_facts_of` | 133->110 | a response met again at a place not above the known one | the same response twice with the second place lower: never with rows in order (an invariant) |

`discovery.py` and `forks.py` (2 items):

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `discovery.sessions` | 76->75 | a `.claude/projects` that is a file | a file named `projects` under a `.claude` folder of the desktop folder |
| `forks._pairs_of` | 84->83 | the same session twice for one identifier | two events with the same `event_uid` in one session |

`mapping.py` (9 items):

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `_map_response` | 342->349 | an assistant record whose `message` holds no `usage` object | a record of the model without `usage` |
| `_map_permission` | 477 | a permission decision on a record that holds no `tool_result` block | a record with `permissionDecision` whose `message` holds no `tool_result` block |
| `_map_permission` | 481->485 | a source that is not a text, or an unknown source already seen | a permission whose `source` is None; or two records with the same unknown source |
| `_map_permission` | 494 | a permission decision whose `tool_use_id` names no call the mapping holds | a record with `permissionDecision` before any `tool_use` of that call |
| `_tool_call` | 534->543 | a `tool_use` block whose `name` is not a text | a `tool_use` block without `name` |
| `_merge_token_parts` | 621->616 | a later line of one response with a token part lower than or equal to the kept one | a response over two lines whose second usage is lower |
| `_merge_requests` | 729->726 | the same for the requests of the server | a response over two records whose second `server_tool_use` count is lower |
| `_content_text` | 773 | a content that is neither a text nor a list | a record of the person or of the queue whose `content` is a number or absent |
| `_queued_of` | 851 | a queue operation that is not `enqueue` | a `queue-operation` record with `"operation": "dequeue"` |

`reading.py` (5 items):

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `read_file` | 72 | a file of zero bytes | an empty session file |
| `read_sessions` | 172 | a warning of `assign_forks` added by the reading | two sessions with the same identifier read through `read_sessions` |
| `_name_file` | 182->exit | an `invalid_record` warning whose `file` is not an index of the files | the mapping always writes the order of the file: only a warning built by hand |
| `_add_warning` | 192 | a second warning with the same code and value | two unknown record types of the same type and version in one reading |
| `_warning_key` | 222 | the key of an `unknown_entrypoint` warning | a session whose first record holds an entrypoint value that no table lists |

`retention.py` (2 items):

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `retention` | 83->85 | a managed settings file that holds the desktop setting | a managed file with the desktop setting, for `claude-desktop` |
| `_managed_values` | 96-98 | an adapter without `managed_file` asked for the retention of the desktop tool | `ClaudeCodeAdapter()` with no file, `tool="claude-desktop"`, and a system that is not the running one (the running system would read the managed settings of the machine, which no test may do) |

`size.py` (11 items):

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `size_counters` | 56->60 | an input without a `file_path` text | an `Edit` whose input holds no path |
| `size_counters` | 58->60 | a path without an extension | an `Edit` on a file named `Makefile` |
| `size_counters` | 67->69 | an `Edit` whose result holds no patch and whose input gives no line count | an `Edit` without `new_string` and `old_string`, with a result without `structuredPatch` |
| `_patch_counts` | 82 | a hunk that is not an object | a `structuredPatch` with a hunk that is a list |
| `_patch_counts` | 85 | a hunk without a list of `lines` | a hunk whose `lines` is a text |
| `_patch_counts` | 88 | a line that is not a text | a hunk whose `lines` holds a number |
| `_input_counts` | 106->108 | a `Write` whose `content` is not a text | a `Write` without `content` |
| `_input_counts` | 112->126 | a `NotebookEdit` without `new_source` | a `NotebookEdit` whose input lacks `new_source` |
| `_input_counts` | 122->124 | an `Edit` without `new_string`, or a `MultiEdit` without `edits` | an `Edit` whose input lacks `new_string` |
| `_input_counts` | 124->126 | an `Edit` without `old_string` | an `Edit` whose input lacks `old_string` |
| `_sum_of` | 138 | a `MultiEdit` whose `edits` is not a list | a `MultiEdit` whose `edits` is a text |

`subagents.py` (4 items):

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `link_subagents` | 65 | a block that is not a `tool_result` in the record of a subagent result | a record with `agentId` whose `message` holds a `text` block |
| `link_subagents` | 68 | a `tool_result` block without a `tool_use_id` text | a `tool_result` block without `tool_use_id` |
| `link_subagents` | 69->71 | a second `tool_result` block in one record (`parent` already set) | a record of a subagent with two `tool_result` blocks |
| `_tool_inputs` | 129->125 | a `tool_use` block whose `id` is not a text or is empty | a `tool_use` block with `"id": ""` |

**The reports, `reports/frozen.py`** (2 items)

| Function | Item | What never runs | What a test would need |
|---|---|---|---|
| `frozen_list` | 321->324 | a frozen report whose document holds no day | a frozen file whose document has no `days` |
| `_located` | 464->463 | a work item of the day of now without a project | no document of today holds one (the last section) |

What the three groups do not hold:

- No missed line of the three groups runs in a subprocess alone. Three files of the suite launch subprocesses; a line
  of the package that runs in a child alone is counted as missed, and some lines of `cli/` may be of that kind:
  measuring them needs `COVERAGE_PROCESS_START`, a configuration that nothing wrote here.
- No missed line depends on the platform or on the interpreter. The run was on Windows and on CPython 3.13.5: the
  branches of the other systems run on Linux and macOS, as the workflow does.
- Two arcs of `_facts_of` (111->113 and 133->110) are invariants of the reading, which the rows come in order: a test
  reaches them only with a sequence built by hand, which would test the test.

The tables name 50 items: ingestion 8, the adapter 40, the reports 2. Four are out of reach of a test on
invented records: the two invariants, a warning that the mapping builds always whole (`_name_file`), and the arc of
`_located`. The 46 others are tests that the review of a milestone can write; the first to write are the empty file
(`read_file`), the state file that is not an object (`SourcesState.load`), and the malformed records of `size.py`,
which a later version of a native log can produce.

## Verdicts proposed

The owner rules: nothing is adopted by this research. Each verdict reads its tool against `tests/style.py`, the
checker of the standard library, which holds the three rules of CLAUDE.md that no general tool knows: the words under
_Avoid_ in the identifiers, the type hints on the public functions, and the limit of 99 columns.

| Tool | Findings | Defect | False positive | Verdict proposed | Cost |
|---|---|---|---|---|---|
| pyright | 255 | 0 | 80 | defer | one package with a second runtime (Node); about 80 findings to exempt |
| mypy | 110 | 0 | 40 | defer | a compiled package by platform, or six packages of pure Python; about 40 to exempt |
| ruff | 274 | 0 | 12 | adopt, with the rules `F` alone | one compiled package; a section of one line; no exemption |
| coverage | — | — | — | adopt, as a measure and not as a gate | one package; no configuration; about 200 s by run |

### ruff: adopt, with the rules `F` alone

- Its defaults give 274 findings: 262 are of style, and 185 come from five rules that the project never adopted
  (ISC004 72, SIM117 35, I001 35, RUF059 24, UP017 19). The defaults are wider than the note of November read them.
- The rules `F` are those of pyflakes: a name not defined, an import or a variable not used, an import hidden by a
  variable, a fault of an f-string. Run alone on the copy (`ruff check --isolated --select F src tests prototype`),
  they give 18 findings in 4 rules, and each one is true: F401 9 (5 of them in `src`), F402 4, F841 4, F541 1. The
  tool repairs 8 with `--fix` and 4 more with `--unsafe-fixes`; 6 stay for a hand. `tests/style.py` reads none of
  these, and no test of the repository either.
- The limit of the line stays with `tests/style.py`, which reads `src` and `tests`. Read by `ruff` at 99 columns
  (E501) on the same two folders, the rule gives no finding: the two checkers agree where the checker of the project
  reads. The 95 findings that it gives are all in `prototype/`, which `tests/style.py` does not read.
- The cost: one package to follow through `uvx`, nothing in the environment of the repository; a section `[tool.ruff]`
  of one line in `pyproject.toml`; one step in the workflow; and the 18 repairs, once.
- Not measured here: `pyflakes`, the same family of rules in one package of pure Python, is the narrower choice for
  an owner who wants the smallest package.

### coverage: adopt, as a measure and not as a gate

- `src` is covered at 97.3 % of its lines and 92.3 % of its branches; `tests` at 99.4 % and 94.6 %.
- The three groups hold 50 lines and arcs that no test runs, named above: most are the guards against a malformed
  record. They are tests to write, not a threshold to keep.
- A threshold in the workflow makes a run red for a number, not for a defect. Coverage stays a measure: by hand, on
  a copy, before the review of a milestone, as the benchmark runs by hand before a release.

### pyright and mypy: defer

- Neither names a defect on 7,883 statements: 255 and 110 findings, 0 defect. Of the findings of pyright, 134 are in
  the tests, where a value read from JSON is optional by nature.
- 80 and 40 are false positives, and 45 of them sit on two causes: a platform (the import under `if _WINDOWS`) and the
  attributes of a `Decoded` present by its `state`. To adopt one is to keep a baseline of about that size.
- Their findings of style name one subject for a pass of review, with no tool: the invariance of `list` and `Mapping`
  where `Sequence` or `Iterable` fits (31 and 15), and a dict built step by step, whose first literal fixes the type
  of every value (8 and 9).
- The numbers do not separate the two: 121 and 110 findings in `src`. If one is adopted one day, on `src` alone and in
  its basic mode, the costs differ: pyright is one package that carries a second runtime; mypy follows the platforms
  of Python. The trigger to read them again is a defect of types that the suite lets through: this run found none.

### The type of a bucket

The four findings on `names.work_items[(project, work_item)]` are false positives of one cause. `Bucket` is
`tuple[str | None, str | None]`, and a work item always belongs to one project (`metrics.md` › Attribution): the type
is wider than the rule. A probe through the real code, on the stores of the tests, shows the rule held at each door:

- the command `declared add manual-entry --work-item …` without `--project` stops with the exit code 2
  (`missing_argument`);
- the writer of the store refuses an event whose `project` is a null (`ValueError`: an absent field is never written
  as null);
- an event of the store that holds a work item and no `project` — a manual entry, an entry of a confirmation, an
  annotation — is refused by the reader as a line not valid (`broken_line`, and the report exits 3), and gives no
  bucket.

The arc of `_located` that would skip a work item of the day of now without a project is taken by no document of
today: the day of a report never holds a work item without a project. A type that carries the rule would remove the
cause: a point for the review of the milestone, not a change of this research.
