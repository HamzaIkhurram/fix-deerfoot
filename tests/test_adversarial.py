"""The mandatory adversarial cases, each against a real SUMO run."""
import json
import statistics as st
from concurrent.futures import ThreadPoolExecutor

import pytest
import sumolib

from fixdeerfoot.experiment import run_one
from fixdeerfoot.network import ROOT, build
from fixdeerfoot.queue_model import queue_by_cycle

CFG = json.loads((ROOT / "scenarios/exp001/config.json").read_text()) | {"demand_s": 2400, "clearance_s": 1200}
BASE = {"id": "T", "left_per_cycle": 15, "sb_left_green_s": 18, "through_vph": 900, "side_vph": 100}
CASES = {
    "below": {"left_per_cycle": 4},
    "at_capacity": {"left_per_cycle": 7.6},
    "above": {},
    "above_uniform": {"random_arrivals": False},
    "zero_green": {"sb_left_green_s": 0},
    "blocked_ramp": {"block_receiving_ramp": True},
    "no_traffic": {"left_per_cycle": 0, "through_vph": 0, "side_vph": 0},
    "adjacent_oversaturated": {"through_vph": 3600, "side_vph": 1200},
    "only_left": {"through_vph": 0, "side_vph": 0},
    "cheap_green": {"left_per_cycle": 7.6, "eastbound_vph": 1200},
    "costly_green": {"left_per_cycle": 7.6, "eastbound_vph": 1200, "sb_left_green_s": 40},
}


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    work = tmp_path_factory.mktemp("adv")
    net = build(work)
    with ThreadPoolExecutor(4) as ex:
        got = ex.map(lambda k: run_one(CFG, net, BASE | CASES[k] | {"id": k}, 1, work), CASES)
        return dict(zip(CASES, got))


@pytest.mark.parametrize("case", CASES)
def test_every_vehicle_is_accounted_for(runs, case):
    r = runs[case]
    assert r["loaded"] == r["finished"] + r["running_end"] + r["waiting_end"]
    assert r["arrivals"] == r["departures"] + r["unserved_at_end"]
    assert r["teleports"] == 0


def test_no_traffic(runs):
    assert runs["no_traffic"]["loaded"] == 0


def test_below_capacity_queue_does_not_grow(runs):
    q = runs["below"]["queue_by_cycle"]
    assert st.mean(q[10:]) - st.mean(q[2:10]) < 4


def test_at_capacity_random_queue_exceeds_the_deterministic_zero(runs):
    assert queue_by_cycle(7.6, 7.6, 20)[-1] == 0
    assert max(runs["at_capacity"]["queue_by_cycle"]) > 7.6


def test_above_capacity_matches_hand_calculation(runs):
    r = runs["above_uniform"]
    served = st.mean(r["discharge_per_cycle"][3:])
    assert r["queue_by_cycle"][9] == pytest.approx(queue_by_cycle(15, served, 10)[-1], abs=8)


def test_queue_longer_than_the_left_bay_delays_through_traffic(runs):
    assert runs["above"]["tail_m_max"] > CFG["landmarks_m"]["left_bay_full"]
    assert runs["above"]["mean_trip_s"]["through"] > 1.15 * runs["below"]["mean_trip_s"]["through"]


def test_zero_green_discharges_nobody(runs):
    assert runs["zero_green"]["departures"] == 0
    assert runs["zero_green"]["unserved_at_end"] == runs["zero_green"]["arrivals"]


def test_blocked_ramp_stops_discharge_without_losing_vehicles(runs):
    r = runs["blocked_ramp"]
    # Only the few cars that fit on the ramp behind the parked ones can leave the stop line.
    assert r["departures"] <= 12
    assert r["unserved_at_end"] == r["arrivals"] - r["departures"] >= 0.95 * r["arrivals"]


def test_run_that_ends_early_still_reports_unserved_vehicles(runs):
    r = runs["above"]
    assert r["unserved_at_end"] > 0 and r["mean_trip_s"]["left"] > 600


def test_oversaturated_neighbour_starves_the_ramp_signal(runs):
    assert sum(runs["adjacent_oversaturated"]["discharge_per_cycle"]) < sum(runs["above"]["discharge_per_cycle"])


def test_unbalanced_demand_leaves_the_left_turn_capacity_unchanged(runs):
    assert st.mean(runs["only_left"]["discharge_per_cycle"][3:]) == pytest.approx(
        st.mean(runs["above"]["discharge_per_cycle"][3:]), rel=0.15)


def test_local_gain_can_be_a_network_loss(runs):
    a, b = runs["cheap_green"], runs["costly_green"]
    assert b["mean_trip_s"]["left"] < a["mean_trip_s"]["left"]
    assert b["network_vehicle_hours"] > a["network_vehicle_hours"]


def test_speeds_and_discharge_stay_physical(runs):
    # 18 s of green cannot pass more than one vehicle per 1.5 s, plus two on amber.
    assert max(runs["above"]["discharge_per_cycle"]) <= 18 / 1.5 + 2


def test_lane_counts_match_city_markings_on_the_bridge(tmp_path):
    from shapely.geometry import LineString, shape
    marks = json.loads((ROOT / "data/raw/coc_road_marking_lines_32ave.geojson").read_text())["features"]
    net = sumolib.net.readNet(str(build(tmp_path)))
    for station in (30, 60, 90):
        lon = -114.0347442 + station / 69930
        cut = LineString([(lon, 51.08140), (lon, 51.08160)])
        hits = sorted((p.y - 51.0814) * 111320 for f in marks if not (i := shape(f["geometry"]).intersection(cut)).is_empty
                      for p in getattr(i, "geoms", [i]))
        # Two eastbound and two westbound lane lines, each pair one lane apart.
        assert len(hits) == 4
        assert hits[1] - hits[0] == pytest.approx(3.7, abs=0.3) and hits[3] - hits[2] == pytest.approx(3.7, abs=0.3)
    assert net.getEdge("474588247").getLaneNumber() == net.getEdge("23349992").getLaneNumber() == 3
