"""Network and simulation checks against real SUMO runs."""
import json

import pytest
import sumolib

from fixdeerfoot.experiment import back_of_queue, run_one
from fixdeerfoot.network import ROOT, build, signal_plans

CFG = json.loads((ROOT / "scenarios/exp001/config.json").read_text())
CFG |= {"demand_s": 1200, "clearance_s": 1200}


@pytest.fixture(scope="session")
def net(tmp_path_factory):
    return build(tmp_path_factory.mktemp("net"))


def scenario(**kw):
    return {"id": "T", "left_per_cycle": 15, "sb_left_green_s": 18, "through_vph": 900, "side_vph": 100} | kw


def test_bridge_has_one_left_and_two_through_lanes(net):
    e = sumolib.net.readNet(str(net)).getEdge(CFG["left_path_to_stop_line"][-1])
    dirs = {c.getFromLane().getIndex(): c.getDirection() for cs in e.getOutgoing().values() for c in cs if c.getDirection() != "t"}
    assert dirs == {0: "s", 1: "s", 2: "l"}


def test_deerfoot_passes_under_32_avenue_without_connecting(net):
    n = sumolib.net.readNet(str(net))
    for e in n.getEdges():
        if e.getName() == "Deerfoot Trail NE":
            assert all(o.getName() != "32 Avenue NE" for o in e.getOutgoing())


def test_no_conflicting_greens(net, tmp_path):
    n = sumolib.net.readNet(str(net), withPrograms=True)
    sig = signal_plans(net, tmp_path, 120, 30, 15, {})
    conns = {t.getID(): {i: a for a, _, i in t.getConnections()} for t in n.getTrafficLights()}
    turn = {t.getID(): {i: a.getConnection(b).getDirection() for a, b, i in t.getConnections()} for t in n.getTrafficLights()}
    for tl in sumolib.xml.parse(str(sig), "tlLogic"):
        assert sum(float(p.duration) for p in tl.phase) == 120
        for p in tl.phase:
            on = [i for i, c in enumerate(p.state) if c in "Gy"]
            main = {conns[tl.id][i].getEdge().getName() == "32 Avenue NE" for i in on}
            assert len(main) <= 1, "side road and 32 Avenue green together"
            lefts = {conns[tl.id][i].getEdge().getID() for i in on if turn[tl.id][i] in "lL"}
            throughs = {conns[tl.id][i].getEdge().getID() for i in on if turn[tl.id][i] == "s"}
            if main == {True} and lefts and throughs:
                assert lefts == throughs, "protected left runs against opposing through traffic"


def test_back_of_queue_ignores_vehicles_waiting_at_an_upstream_signal():
    queue = [(5.0 + 7.5 * i, 0.0) for i in range(10)]
    assert back_of_queue(queue + [(973.0, 0.0)], 60) == 72.5
    assert back_of_queue([(973.0, 0.0)], 60) == 0


def test_vehicles_are_conserved_and_accounted_for(net, tmp_path):
    r = run_one(CFG, net, scenario(), 1, tmp_path)
    assert r["loaded"] == r["finished"] + r["running_end"] + r["waiting_end"]
    assert r["arrivals"] == r["departures"] + r["unserved_at_end"]
    assert r["teleports"] == 0


def test_same_seed_same_result_different_seed_differs(net, tmp_path):
    a = run_one(CFG, net, scenario(), 1, tmp_path / "a")
    assert a == run_one(CFG, net, scenario(), 1, tmp_path / "b")
    assert a != run_one(CFG, net, scenario(), 2, tmp_path / "c")


def test_zero_left_demand_gives_no_queue(net, tmp_path):
    r = run_one(CFG, net, scenario(left_per_cycle=0), 1, tmp_path)
    assert r["arrivals"] == 0 and r["tail_m_max"] == 0


def test_near_zero_green_blocks_the_movement(net, tmp_path):
    r = run_one(CFG, net, scenario(sb_left_green_s=1), 1, tmp_path)
    assert r["departures"] <= 2 * (CFG["demand_s"] + CFG["clearance_s"]) / CFG["cycle_s"]
    assert r["unserved_at_end"] > 100
