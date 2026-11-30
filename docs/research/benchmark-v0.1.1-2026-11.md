# Benchmark — release 0.1.1, 2026-11-30

The run of `tests/benchmark.py` (30 days, 300,000 invented lines, 270,000 events) at the commit
`bec6477` of `patch-0.1.1`, on the owner's laptop, run by hand through the controller at the
owner's word for the release (architecture.md › Release, step 2). The release commit changes
only the version and the README, so this run measures the code of `v0.1.1`. Each time is one
command through `cli.main`, timed from its call to its end: in the time are the reading of the
two configurations, the command, and the JSON document that it writes into a stream in memory;
outside every time are the start of the interpreter and the imports, and the writing of the
invented native logs.

The four commands, with the criterion of product.md › Acceptance criteria (10):

- the first ingestion, `ingest --json`: 51.182 s (less than 1 minute);
- the daily timesheet of one month, `report timesheet --from 2026-11-01 --to 2026-11-30 --json`:
  21.101 s (less than 30 seconds);
- the timesheet of one day, `timesheet 2026-11-30 --json`: 1.302 s (less than 5 seconds);
- the report of one day, `report day 2026-11-30 --json`: 1.292 s (less than 5 seconds).

Processor: Intel64 Family 6 Model 183 Stepping 1, GenuineIntel.

All four times are under their criteria.
