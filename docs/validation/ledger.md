# Verification ledger

Reviews so far were sequential passes by the same author, not independent agents. Nothing here has had
independent review.

| ID | Severity | Defect | Root cause | Fix and regression test | Status |
|---|---|---|---|---|---|
| V-001 | P1 | Queue appeared to reach 1 km within 95 s in every scenario, including the control | Tail measure counted vehicles stopped at the 15A Street signal | `back_of_queue` follows only the platoon that starts at the stop line; `test_back_of_queue_ignores_vehicles_waiting_at_an_upstream_signal` | Fixed, not independently reviewed |
| V-002 | P1 | Longer left green made results worse than shorter green | Signal generator stopped westbound through traffic during the westbound left, which the movements do not require | Same-approach overlap in `signal_plans`; `test_no_conflicting_greens` | Fixed, not independently reviewed |
| V-003 | P2 | At the same 18 s green, discharge is 7.6 per cycle with a 1 s step and 8.5 with 0.5 s | Default car-following saturation flow depends on step length and is not calibrated | None yet. Fix the step and calibrate saturation flow to measured headways | Open |
| V-004 | P2 | OSM lane counts wrong or missing on 32 Avenue | Volunteer data | `data/overrides_32ave.json`, from City markings; `test_bridge_has_one_left_and_two_through_lanes` | Fixed for westbound; eastbound not checked |

## EXP-001 against hand calculation

Q(k+1) = max(0, Q(k) + A − S), with A = 15 and S set to the discharge each run actually achieved.

| Scenario | Discharge per cycle | Hand result after 10 cycles | Simulated (mean ± 95% CI, 10 seeds) |
|---|---|---|---|
| S7_UNIFORM (even arrivals) | 7.57 | 74 | 75 ± 1 |
| S7 (random arrivals) | 7.62 | 74 | 71 ± 8 |
| S12 | 12.84 | 22 | 33 ± 7 |
| S15 | 14.29 | 7 | 23 ± 5 |

The gap in S12 and S15 is expected in direction: close to capacity, random arrivals create queues that the
deterministic formula cannot. The simulated queue also includes normal signal delay (6 vehicles in the control).

## Sensitivity (5 seeds)

- Time step 0.5 s instead of 1 s: queue after 10 cycles is 65 (S7), 24 (S12), 18 (S15). Same ordering.
- Queue gap 40 m instead of 60 m: back of queue at cycle 10 is 584 m against 580 m (S7). No material change.
