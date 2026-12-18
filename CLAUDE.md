# AI Effort Ledger — working rules

## Language and terms

- Code, identifiers, comments, and documentation are in English; reports and skills support English and Italian.
- Use the terms of [GLOSSARY.md](GLOSSARY.md) exactly, and their Italian equivalents in Italian text. Never use a term
  listed under _Avoid_. A new concept gets a glossary entry before it appears in a spec.

## Documents

- `docs/spec/` describes the system as it is: present tense, no revision notes. When a rule changes, edit the sentence.
- A line of prose stops at 120 columns. A row of a table, a field of the front matter, and an address of the web
  can be longer.
- Open points live in the `## To be confirmed` section of the spec they concern. They close by deletion when the owner
  rules: the ruling becomes a sentence in the body or an ADR.
- `docs/adr/`: one decision per file; only for decisions that are hard to reverse, surprising, and a real trade-off.
  Once an ADR is on `master`, only its status line changes, except the removal of private data (see Privacy), which
  never changes the decision. On a feature branch, an ADR that is not yet on `master` is edited directly.
- `docs/research/`: dated, point-in-time notes; ratios only, except the run times and the processor of the benchmark
  ([architecture.md](docs/spec/architecture.md) › Tests), which measures invented data.
- `docs/plans/`: the implementation plans, one by phase; a plan records an intention, and its status line says
  whether the owner approved it and whether it is complete.
- `backlog/`: the tasks of Backlog.md, one by unit of a plan; change a status only with the `backlog` command.
- A divergence between documentation and code is flagged, not resolved silently: one dated line in
  `~/.claude/escalations.md` and an item in the `To be confirmed` section of the spec.

## Privacy

- The repository is public. No tracked file holds personal absolute values, real folder names, or internal project
  names; examples use neutral names such as `D:\Work\Product`.
- Never copy prompt, response, tool input, or code text out of native logs, also not into tests or fixtures.
- Personal measurements go only to `prototype/out/`, which git ignores.
- Never run git inside a folder taken from a native log; read the `.git` files instead (ADR 0004).

## Core

- `src/ai_effort_ledger/` is the product. Its modules, their dependencies, and their build order follow
  [docs/spec/architecture.md](docs/spec/architecture.md); a module never imports a module that depends on it.
- `plugin/` and `.claude-plugin/marketplace.json` are the plugin of the ledger and its marketplace, files of the
  repository beside the package ([architecture.md](docs/spec/architecture.md) › Project structure);
  `tests/test_plugin.py` reads them.
- Tests: `python -I -m unittest discover -s tests`, in a virtual environment with the package installed in editable mode
  (`uv pip install -e .`). Write the failing test first. Fixtures are written by hand with invented text (see Privacy).
- The static check: `python -I tests/style.py` reads `src/` and `tests/` and names lines over 99 columns, public
  functions without type hints, and identifiers that hold an _Avoid_ word. It also compares every import of the
  package with the table of Modules of [architecture.md](docs/spec/architecture.md): an import that the row of its
  module does not list, and a dependency of a row that no file of the module imports, are findings.
- The benchmark: `python -I tests/benchmark.py`, by hand on a laptop before each release
  ([architecture.md](docs/spec/architecture.md) › Tests).
- Between two releases the version in `pyproject.toml` carries a development mark: a command that writes stops with
  exit code 1 unless `AI_EFFORT_LEDGER_DEVELOPMENT=1`, and the scheduled ingestion is never created
  ([architecture.md](docs/spec/architecture.md) › Runtime).
- Only the standard library and `tzdata` at run time, and `flit_core` to build
  ([build-tool-2026-11.md](docs/research/build-tool-2026-11.md)). Ask the owner before any other dependency, also one
  for development only.
- Names in code use the glossary terms (`human_time`, `timesheet_confirmation`, `event_key`), never a term under
  _Avoid_. Public functions have type hints. Python code follows PEP 8, with lines wrapped at 99 columns; docstrings
  are in English.
- Tests never read the native logs, the store, or the configuration of the machine: they use temporary folders.

## Prototype

- `prototype/` is throw-away: it answers questions for the spec and is not the core.
- Run Python with `-I`. Tests: `python -I -m unittest discover -s prototype/tests`.
- Measure: `python -I prototype/measure.py`; survey and validate on a copy of the native logs:
  `python -I prototype/survey.py --snapshot <folder with cc/ and desktop/<n>/>` and
  `python -I prototype/validate.py --snapshot <folder with cc/ and desktop/<n>/>`.
