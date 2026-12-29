# Verification ledger

Reviews so far were sequential passes by the same author, not independent agents. Nothing here has had
independent review.

| ID | Severity | Defect | Root cause | Fix and regression test | Status |
|---|---|---|---|---|---|
| V-001 | P1 | Queue appeared to reach 1 km within 95 s in every scenario, including the control | Tail measure counted vehicles stopped at the 15A Street signal | `back_of_queue` follows only the platoon that starts at the stop line; `test_back_of_queue_ignores_vehicles_waiting_at_an_upstream_signal` | Fixed, not independently reviewed |
| V-002 | P1 | Longer left green made results worse than shorter green | Signal generator stopped westbound through traffic during the westbound left, which the movements do not require | Same-approach overlap in `signal_plans`; `test_no_conflicting_greens` | Fixed, not independently reviewed |
| V-003 | P2 | At the same 18 s green, discharge is 7.6 per cycle with a 1 s step and 8.5 with 0.5 s | Default car-following saturation flow depends on step length and is not calibrated | None yet. Fix the step and calibrate saturation flow to measured headways | Open |
| V-004 | P2 | OSM lane counts wrong or missing on 32 Avenue | Volunteer data | `data/overrides_32ave.json`, from City markings; `test_bridge_has_one_left_and_two_through_lanes`, `test_lane_counts_match_city_markings_on_the_bridge` | Fixed for westbound and for eastbound over the bridge. Eastbound east of the northbound ramp signal is still uncorrected: markings show an extra lane that OSM lacks |
| V-005 | P1 | EXP-001 made extra left-turn green look free | It loads no eastbound traffic, which is what loses the green time | EXP-002 sweeps eastbound demand; `test_local_gain_can_be_a_network_loss` | Fixed by EXP-002, not independently reviewed. EXP-001 must not be used to compare treatments |
| V-006 | P3 | Model stop line is about 12 m west of the reference point used for landmark distances | Junction joining in netconvert | None. Queue arrival times at 12 Street are early by roughly 1.6 vehicles | Open |
| V-007 | P3 | Lanes are 3.2 m wide in the model and about 3.6 to 3.7 m in the City markings | netconvert default | None. No effect on queues; matters for any check of whether a design fits | Open |

## EXP-001 against hand calculation

Q(k+1) = max(0, Q(k) + A − S), with A = 15 and S set to the discharge each run actually achieved.

| Scenario | Discharge per cycle | Hand result after 10 cycles | Simulated (mean ± 95% CI, 10 seeds) |
|---|---|---|---|
| S7_UNIFORM (even arrivals) | 7.61 | 74 | 75 ± 1 |
| S7 (random arrivals) | 7.56 | 74 | 71 ± 8 |
| S12 | 12.85 | 22 | 33 ± 8 |
| S15 | 14.33 | 7 | 22 ± 6 |

The gap in S12 and S15 is expected in direction: close to capacity, random arrivals create queues that the
deterministic formula cannot. The simulated queue also includes normal signal delay (6 vehicles in the control).

## EXP-002: who pays for the green time

Change in total vehicle-hours over the run, paired by seed (mean ± 95% CI, 5 seeds). Negative is better.

| Eastbound demand (veh/h, assumed) | Left green 18 s to 29 s | Left green 29 s to 34 s |
|---|---|---|
| 0 | −91 ± 10 | −10 ± 5 |
| 900 | −93 ± 23 | −12 ± 5 |
| 1200 | −95 ± 30 | +2 ± 9 |
| 1500 | −78 ± 12 | +27 ± 5 |

If 15 vehicles really arrive per cycle, some extra green helps at every eastbound level tested, but the last
5 s turn into a network loss as eastbound demand rises. Ramp traffic is still missing and would add to the cost.

## Adversarial cases

| Case from the brief | Test |
|---|---|
| Zero demand | `test_no_traffic`, `test_zero_left_demand_gives_no_queue` |
| Below, at and above capacity | `test_below_capacity_…`, `test_at_capacity_…`, `test_above_capacity_…` |
| Completely blocked downstream link | `test_blocked_ramp_stops_discharge_without_losing_vehicles` |
| Zero effective green | `test_zero_green_discharges_nobody` |
| Oversaturated adjacent intersection | `test_oversaturated_neighbour_starves_the_ramp_signal` |
| Queue longer than its storage | `test_queue_longer_than_the_left_bay_delays_through_traffic` |
| Unbalanced demand | `test_unbalanced_demand_leaves_the_left_turn_capacity_unchanged` |
| Identical seeds | `test_same_seed_same_result_different_seed_differs` |
| Ends before the queue clears | `test_run_that_ends_early_still_reports_unserved_vehicles` |
| Local gain, network loss | `test_local_gain_can_be_a_network_loss` |

Random demand was also checked over 40 seeds: 298 left-turners on average against 300 intended (standard error 2.7).

## Sensitivity (5 seeds, run before the V-004 eastbound correction)

- Time step 0.5 s instead of 1 s: queue after 10 cycles is 65 (S7), 24 (S12), 18 (S15). Same ordering.
- Queue gap 40 m instead of 60 m: back of queue at cycle 10 is 584 m against 580 m (S7). No material change.
