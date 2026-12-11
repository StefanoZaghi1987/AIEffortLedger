# A Linux environment and its host on one store folder — check of December 2026

Point-in-time research: a check by hand of the release 0.1.1 on 2026-12-10 and 2026-12-11. The owner ruled that Phase 2
covers the person who works in a Linux environment that runs in a virtual machine on the computer, such as WSL, with
the store of the environment in the store folder of the host, with no file-sync service. Before any code of Phase 2,
the check ran the release on the two systems with ONE store folder, to learn which clauses of that sentence the release
already holds. It changes no figure of a person: the native logs are invented, the two stores of the person were never
read, every folder of the check was temporary, and the identifiers of its two machines are not kept here. The
specifications are the current truth of the product; this file is not updated.

## Method

- The host: Windows 11, with the release 0.1.1 installed as a tool of `uv`.
- The environment: WSL 3.0.5, with a distribution that holds Ubuntu 26.04 and Python 3.14. A temporary environment under
  `/tmp` of the distribution received the wheel of the release and a wheel of `tzdata` with no network; it was removed
  after the check, and the distributions were stopped as they were found. A second distribution probed (Ubuntu 22.04)
  holds Python 3.10, below the 3.11 that the package asks for.
- Each system ran the ledger with a temporary home, so neither read or wrote the machine configuration, the default
  store, or the folders of native logs of the person. `setup` ran with `--schedule no`: the scheduled ingestion of the
  host was read and not touched.
- ONE store folder under `%TEMP%` of the host. The host wrote to it directly; the environment wrote to it through the
  folder where WSL mounts the drive of the host (`/mnt/<drive>/…`, a file system of type `9p`).
- Native logs: sessions of Claude Code written by hand with invented text and invented identifiers: three by system,
  then forty by system for two ingestions that start together.
- A comparison of two reports is a comparison of their JSON documents leaf by leaf.

## What held

1. **The install.** The release installs and runs in the environment from its wheels: `version` gives `0.1.1`.
2. **Two machines.** `setup` on the one folder from each system gives two machine identifiers. The machine
   configuration of the environment stays in the machine-local folder of the environment, never in the store. The
   second `setup` keeps the person configuration that the first wrote.
3. **The segments.** Each system appends to its own `segments/<machine>/<YYYY-MM>.jsonl`. Every name that the
   environment writes is valid on the host, and the segments of the two systems end their lines with LF.
4. **The same figures.** The report of a day and the timesheet of a day, read from the host and from the environment,
   are identical leaf by leaf. Each system reads whole the segment of the other: the size and the chained hash of the
   segment of the other system are the same in the two documents.
5. **Every command that writes.** The other system reads the same document: an entry appended to the person
   configuration from the environment; a manual entry written from the environment; a retraction written by the host;
   a frozen report written from the environment, with a name that is valid on the host; a machine label changed from
   the environment.
6. **Two ingestions that start together.** Two processes started by one command of the shell, with forty new sessions
   by system: both complete with no warning, and the two segments are whole. The check did not measure whether the
   two runs overlapped in time.
7. **A purge across the two systems.** The host writes the purge of a key of an event of the environment: both systems
   read the same figures at once. The next ingestion of the environment that appends an event removes the blocked copy
   from the segment of the environment, by a new file put in the place of the old one, through the mount.
8. **The zone.** The environment gave the local time with the offset of the host, +01:00 on the days of the check.

## What the check read besides

- The two systems name one folder by two paths (`C:\…` and `/mnt/c/…`), so each computes its own `<store>
  ([architecture.md](../spec/architecture.md) › Files of a machine): the lock, the record of the sources, and the local
  index of each system are in the machine-local folder of that system. The person configuration is the only file of the
  store that the two systems changed, each in turn.
- The person configuration ends its lines as the system that wrote each line does: CRLF from the host, which created
  the file, and LF from the environment, which appended to it. The two systems read the same entries.
- Each distribution of WSL has its own `/etc/machine-id` and its own home folder, so two distributions are two
  machines.

## What was not verified

- `ingest --detach` in the environment: the release 0.1.1 has no `--detach`. The test install of Phase 2 reads whether
  the copy outlives the session there.
- A scheduled ingestion in the environment, which has no session at logon unless the person configures one.
- Two versions of the ledger, one on each system.
- Another Linux environment than WSL, and a store folder on a network share.
- The time that an ingestion takes through the mount: the sessions were few.
