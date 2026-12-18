# The macOS legs of the workflow that no runner takes — research of December 2026

Point-in-time research on the macOS legs of the matrix of `.github/workflows/tests.yml`: GitHub cancels such a leg when
no runner takes it within fifteen minutes, and the run reads "failure" although no test ran. Facts are the state on
2026-12-18 and change with the capacity of GitHub; the workflow file is the current truth, this file is not updated.

The measure is that of this repository: the legs of its last 45 runs, 2026-11-30 to 2026-12-17, read through the API of
GitHub by a script that reads only. The other facts come from the documentation of GitHub Actions and from two issues of
its repositories, read by sections on 2026-12-18. The repository is public and on the Free plan: its runners are the
standard hosted runners.

## 1. The symptom, measured

- macOS: 17 of the 90 legs were cancelled in the queue, each fifteen minutes after its run began, with no step run. The
  73 that a runner took all passed: 56 within a minute, 11 after about five minutes, 6 after about ten minutes.
- Linux and Windows: 90 of the 90 legs each were taken, in 24 seconds at most.
- By run: 12 of the 45 lost a macOS leg to the queue (both in 5 runs, one in 7); in the last 12 runs, 8.
- So a red run of macOS has two causes only: a test that fails, or a leg that never starts. In these 45 runs the first
  never happened: every red run of macOS is the second.

## 2. What GitHub says

- The annotations of a cancelled leg (the API of GitHub): a failure, "The job was not acquired by Runner of type hosted
  even after multiple attempts", and a notice, "Due to capacity constraints, jobs targeting macOS arm64 runners may
  experience longer queue times."
- `actions/runner-images`, issue 15291 (opened 2026-11-10, open on 2026-12-18). A contributor of the repository
  writes on 2026-11-12 that "a macOS arm64 machine is assigned but never comes online", so the leg is put in the queue
  again and cancelled after fifteen minutes; that "It's intermittent on the hosting side and not caused by the image";
  and that the legs on Intel of the same runs were not touched. On 2026-11-20: "These jobs are cancelled
  because no machine becomes available in time"; it is a capacity issue of the hosted runners of macOS and not of
  their images, seen on arm64 `macos-15` and `macos-26` and occasionally on `macos-15-intel`; a re-run does not help
  reliably (it can take several attempts); "We don't have an ETA yet".
- `actions/runner`, issue 4833 (opened 2026-11-02, open on 2026-12-18): "GitHub-hosted macOS jobs are repeatedly
  cancelled after approximately 15 minutes without ever acquiring a runner", on `macos-26`, `macos-15` and
  `macos-latest`.
- The documentation of the hosted runners: "During periods of high demand, jobs that run on macOS runners may take
  longer to start. GitHub monitors macOS usage and plans capacity to meet demand over time."

The fifteen minutes are those of the service. `timeout-minutes` is "the maximum number of minutes to let a job run
before GitHub automatically cancels it": it bounds a leg that runs, and the workflow sets none.

## 3. The runner types of today

| Type | Labels of a public repository | Machine | The queue |
|---|---|---|---|
| arm64 (Apple Silicon) | `macos-latest`, `macos-15`, `macos-26`, `xcode-27` | 3 CPU, 7 GB | the type that the notice names |
| Intel (x64) | `macos-15-intel`, `macos-26-intel` | 4 CPU, 14 GB | hit less often (issue 15291) |

`macos-latest` is macOS 26 on arm64 (the README of `actions/runner-images`), and GitHub supports "the latest 2 versions
of an OS".

## 4. What a workflow can do, and what it cannot

- Retry a leg: the syntax of a workflow, read whole, names no key that retries a leg of a matrix. The workarounds named
  in issue 15291 are a re-run by another workflow, a fallback on a label of Intel, and a re-run by hand.
- A re-run by another workflow: the event `workflow_run` "will only trigger a workflow run if the workflow file
  exists on the default branch", so no retry of that kind acts on a branch of work.
- A re-run by hand: "Re-run failed jobs" runs again the failed legs and those that depend on them (`gh run rerun <id>
  --failed`); a run can be re-run "up to 30 days after its initial run" and "a maximum of 50 times". It costs the
  fifteen minutes again.
- A fallback inside the workflow (a leg that starts when the first is cancelled) keeps the run red: a leg that the
  service cancels counts as a failure of the run, and `continue-on-error` would hide a real failure of the same leg.

## 5. Decision

The two macOS legs of the matrix run on `macos-26-intel`.

1. The architecture of the runner is the variable that the service names, and nothing in the package or in its tests
   reads it: the package is Python of the standard library, and its only use of `platform.machine()` names the processor
   in the benchmark.
2. `architecture.md` › Tests asks Windows, Linux and macOS with Python 3.11 and the newest release: the matrix keeps its
   six legs.
3. macOS 26 is the system of `macos-latest` today, so the system that the tests meet does not change.
4. The cost if wrong: the type of Intel is hit less often, not never. If its legs are cancelled in turn, the next
   step is one macOS leg that runs the two interpreters in turn (one runner by run instead of two). The measure is
   that of § 1, run again after twenty runs.
5. The return: when issue 15291 closes, or when twenty runs on a label of arm64 lose no leg.

## Sources

| Fact | Source | Read on |
|---|---|---|
| The annotations of a cancelled leg | The API of GitHub, `check-runs/{id}/annotations` | 2026-12-18 |
| The mechanism, the capacity, Intel in the same runs | https://github.com/actions/runner-images/issues/15291 | 2026-12-18 |
| The same on three labels of arm64 | https://github.com/actions/runner/issues/4833 | 2026-12-18 |
| The labels, the machines, the demand | https://docs.github.com/en/actions/reference/runners/github-hosted-runners | 2026-12-18 |
| `macos-latest`, the two versions supported | https://github.com/actions/runner-images#readme | 2026-12-18 |
| `workflow_run` on the default branch | https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows | 2026-12-18 |
| The keys of a leg | https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax | 2026-12-18 |
| The re-run by hand | https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-workflow-runs/re-running-workflows-and-jobs | 2026-12-18 |

## What no primary source says

- The date at which the capacity of arm64 returns (issue 15291 gives none).
- For how long GitHub offers the labels of Intel.
- Whether the type of Intel has more machines or fewer users: the issue gives outcomes, not a figure.
