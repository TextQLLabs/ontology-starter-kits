# OR utilization — the governed definition

**Status:** Adopted · **Surface:** `or_utilization.tql`

The surgical-capacity metric: how much of the allocated operating-room block was actually used. Reads
the **or_case** grain (1 row / surgical case — `notes/grain.md`). The defining trap is *which
numerator over which denominator* — "utilization" means three different things.

## OR utilization = actual in-room minutes / allocated block minutes (prime-time)

Over cases whose `case_date` falls in the window:

```
cases          = COUNT(*)
used_minutes   = SUM(actual_minutes)   -- in-room: wheels-in to wheels-out
block_minutes  = SUM(block_minutes)    -- allocated prime-time block for the room/day
or_utilization = used_minutes / block_minutes
```

- **Numerator = `actual_minutes`, in-room (wheels-in to wheels-out) time** — the real time the room
  was occupied by a case, not the scheduled/booked duration.
- **Denominator = `block_minutes`, the allocated prime-time block** — the staffed, allocated surgical
  window for that room/day (e.g. a 7a–3p block). This is the *capacity that was committed*, which is
  what utilization should measure against. Prime-time hours are a **local policy** (`notes/glossary.md`).

A reported OR utilization without "actual in-room minutes / allocated prime-time block minutes, for
period X" stated is unfooted — the denominator choice swings the number more than anything else.

## Rejected / alternative definitions (name which you mean)

- **In-room/block vs. scheduled/block vs. raw-room/available.** Three common "utilizations":
  (1) **actual in-room / block** — the governed one, measures real use of committed capacity;
  (2) **scheduled / block** — measures booking, not execution (overstates if cases run short or
  cancel); (3) **in-room / total available room-hours** (not just prime-time) — a much lower number
  that includes nights/weekends. The governed metric is (1). Name which when comparing across
  hospitals — they routinely report different ones.
- **Prime-time vs. all-hours.** The block denominator is **prime-time** allocated block. Add-on,
  after-hours, and weekend cases inflate the numerator without a matching block, which can push
  apparent utilization above 100% — that's a signal of off-block volume, not an error, but say so.
- **Turnover time in or out.** `actual_minutes` is wheels-in to wheels-out (case time). Room turnover
  (clean-down between cases) is *not* in the numerator here. "Utilization including turnover" is a
  different, higher number used for staffing — confirm the source's `actual_minutes` boundary.
- **Block utilization vs. block release / abandonment.** This metric does not measure unused block
  that was released back early vs. simply left empty — both show as low utilization. Block-management
  analysis (release rates, first-case on-time starts) needs finer event timestamps the model doesn't
  carry.
- **Case count ≠ utilization.** `cases` is volume; high case count with low utilization means many
  short cases (or a too-large block). Report both.

## On re-point
Confirm `actual_minutes` is in-room (wheels-in/out) and not scheduled or surgeon-time; confirm
`block_minutes` is the allocated **prime-time** block and how it's assigned per room/day (and what
happens to add-on/off-block cases that have no block); confirm `case_date` is the case's operative
date. If the source stores raw wheels-in/wheels-out timestamps instead of `actual_minutes`, derive the
duration (mind the dialect, as in `notes/ed-throughput.md`). Dry-run before benchmarking.
