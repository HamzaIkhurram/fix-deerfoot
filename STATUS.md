# Status

Last updated 2026-12-29.

| Item | State |
|---|---|
| Objective | Establish whether the 32 Avenue NE westbound-to-southbound queue can be modelled credibly |
| Last milestone | EXP-002, which adds the eastbound traffic that pays for extra left-turn green |
| Empirical validation | **None.** No observed count, queue or travel time has been compared with the model |
| Software checks | 42 tests pass, covering every mandatory adversarial case; no teleports; all vehicles accounted for |

## The assumption that could invalidate the most

Peak-hour turning counts and signal timing for the southbound ramp terminal. Whether 15 vehicles arrive and
7 discharge per cycle decides whether this is a signal-timing problem, a geometry problem, or no problem.
Neither number has a source yet.

## Blockers

| ID | Needed | Why it is blocked |
|---|---|---|
| B1 | CalTRACS turning counts: 32 Ave at Deerfoot SB ramp, NB ramp, both 12 St signals | Site terms prohibit automated extraction and redistribution. Needs a manual download, kept outside this repository |
| B2 | Signal timing for the same four signals | Not in open data. Needs a City request or a stopwatch survey |
| B3 | Bridge 382.134 deck width and drawings | The City record has no width. Needs a City or Alberta Transportation request |

## Unresolved assumptions

- Cycle length of 120 s, phase plans, zero offsets, through and side-street volumes (all class D).
- Eastbound demand is swept, not measured. Ramp traffic is not loaded.
- Deerfoot carries no traffic in the model, so a downstream merge limit cannot appear yet.
- Pre-2025 counts predate the fourth Deerfoot lane (Memorial Drive to Airport Trail) and the McKnight
  interchange changes, both completed in 2025. They cannot calibrate today's network without adjustment.

## Next highest-value action

Obtain B1 and B2, then replace the class D inputs and define calibration and holdout periods before tuning.

## Resume

See the commands in [README.md](README.md). Open defects are in [docs/validation/ledger.md](docs/validation/ledger.md).
