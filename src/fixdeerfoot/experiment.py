"""EXP-001: if the owner's per-cycle numbers were true, what would physically follow?

Demand and signal timing are assumptions, so results are conditional and exploratory.
"""
import hashlib
import json
import math
import statistics as st
import subprocess
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import sumolib

from .lifecycle import Lifecycle, State
from .network import OSM, OVERRIDES, ROOT, build, signal_plans

SLOW = 4.2  # m/s; below this a vehicle counts as queued


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write_routes(cfg: dict, sc: dict, path: Path) -> None:
    root = ET.Element("routes")
    ET.SubElement(root, "vType", id="car", **{k: str(v) for k, v in cfg["vehicle_type"].items()})
    flows = {"left": sc["left_per_cycle"] * 3600 / cfg["cycle_s"], "through": sc["through_vph"], "side": sc["side_vph"],
             "eastbound": sc.get("eastbound_vph", 0)}
    for name, vph in flows.items():
        if vph <= 0:
            continue
        r = cfg["routes"][name]
        gap = 3600 / vph
        period = f"exp({1 / gap:.8f})" if sc.get("random_arrivals", True) else f"{gap:.6f}"
        ET.SubElement(root, "flow", id=name, type="car", begin="0", end=str(cfg["demand_s"]), period=period,
                      departLane="best", departSpeed="max", **{"from": r["from"], "to": r["to"]})
    if sc.get("block_receiving_ramp"):
        # One parked vehicle per lane of the southbound on-ramp for the whole run.
        end = cfg["demand_s"] + cfg["clearance_s"]
        for lane in range(2):
            v = ET.Element("vehicle", id=f"blocker.{lane}", type="car", depart="0", departLane=str(lane), departPos="20")
            ET.SubElement(v, "route", edges=cfg["receiving_ramp"])
            ET.SubElement(v, "stop", lane=f"{cfg['receiving_ramp']}_{lane}", endPos="30", duration=str(end + 1))
            root.insert(1, v)
    ET.ElementTree(root).write(path)


def run_one(cfg: dict, net: Path, sc: dict, seed: int, work: Path) -> dict:
    d = work / f"{sc['id']}_{seed}"
    d.mkdir(parents=True, exist_ok=True)
    write_routes(cfg, sc, d / "r.rou.xml")
    sig = signal_plans(net, d, cfg["cycle_s"], cfg["side_green_s"], cfg["left_green_s"],
                       {cfg["sb_terminal_tls"]: sc["sb_left_green_s"]})
    edges = d / "wb_edges.txt"
    edges.write_text("\n".join("edge:" + e for e in cfg["left_path_to_stop_line"]))
    cmd = [sumolib.checkBinary("sumo"), "-n", net, "-a", sig, "-r", d / "r.rou.xml", "--seed", seed,
           "--end", cfg["demand_s"] + cfg["clearance_s"], "--step-length", cfg["step_s"], "--time-to-teleport", -1,
           "--vehroute-output", d / "veh.xml", "--vehroute-output.exit-times", "--vehroute-output.write-unfinished",
           "--vehroute-output.intended-depart", "--tripinfo-output", d / "trip.xml", "--tripinfo-output.write-unfinished",
           "--tripinfo-output.write-undeparted", "--statistic-output", d / "stat.xml", "--no-step-log", "--fcd-output", d / "fcd.xml",
           "--device.fcd.period", 10, "--fcd-output.filter-edges.input-file", edges,
           "--fcd-output.attributes", "x,speed", "--xml-validation", "never"]
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr[-2000:])
    return analyse(cfg, net, d)


def back_of_queue(vehicles: list[tuple[float, float]], max_gap_m: float) -> float:
    """Distance to the last vehicle of the slow platoon that starts at the stop line.

    A gap longer than max_gap_m ends the queue, so vehicles waiting at an upstream signal
    are not counted unless the queue really reaches them.
    """
    back = 0.0
    for dist, speed in sorted(vehicles):
        if dist - back > max_gap_m:
            break
        if speed < SLOW:
            back = max(back, dist)
    return back


def analyse(cfg: dict, net: Path, d: Path) -> dict:
    C, T = cfg["cycle_s"], cfg["demand_s"]
    path = cfg["left_path_to_stop_line"]
    arr, dep, unserved = [], [], 0
    trips: dict[str, list[float]] = {"left": [], "through": [], "side": [], "eastbound": []}
    for t in ET.parse(d / "trip.xml").getroot().iter("tripinfo"):
        kind = t.get("id").split(".")[0]
        if kind == "blocker":
            continue
        # Vehicles that never got in or never got out keep their elapsed time; none are dropped.
        trips[kind].append(max(0.0, float(t.get("duration"))) + float(t.get("departDelay")))
    for v in ET.parse(d / "veh.xml").getroot().iter("vehicle"):
        if not v.get("id").startswith("left."):
            continue
        arr.append(float(v.get("depart")))
        r = v.find("route") if v.find("route") is not None else v.find("routeDistribution")[-1]
        ex = dict(zip(r.get("edges").split(), (float(x) for x in r.get("exitTimes").split())))
        x = ex.get(path[-1], -1)
        if x >= 0:
            dep.append(x)
        else:
            unserved += 1
    s = ET.parse(d / "stat.xml").getroot()
    veh, tele = s.find("vehicles"), s.find("teleports")
    ff = cfg["free_flow_to_stop_line_s"]
    queue = [sum(a + ff <= k * C for a in arr) - sum(x <= k * C for x in dep) for k in range(1, T // C + 1)]
    # Physical back of queue, metres east of the stop line (32 Avenue runs straight east-west here).
    x_stop = sumolib.net.readNet(str(net)).getEdge(path[-1]).getLanes()[-1].getShape()[-1][0]
    tail, reach = [], {}
    for step in ET.parse(d / "fcd.xml").getroot().iter("timestep"):
        xs = [(float(v.get("x")) - x_stop, float(v.get("speed"))) for v in step.iter("vehicle") if v.get("id").startswith("left.")]
        tail.append((float(step.get("time")), back_of_queue(xs, cfg["queue_gap_m"])))
    for name, dist in cfg["landmarks_m"].items():
        reach[name] = next((t for t, f in tail if f >= dist), None)
    dis = [sum((k - 1) * C < x <= k * C for x in dep) for k in range(1, T // C + 1)]
    mean = lambda xs: round(st.mean(xs), 1) if xs else None
    return {
        "arrivals": len(arr), "departures": len(dep), "unserved_at_end": unserved,
        "loaded": int(veh.get("loaded")), "inserted": int(veh.get("inserted")),
        "running_end": int(veh.get("running")), "waiting_end": int(veh.get("waiting")),
        "finished": len([1 for t in ET.parse(d / "trip.xml").getroot().iter("tripinfo") if float(t.get("arrival")) >= 0]),
        "teleports": int(tele.get("total")),
        "queue_by_cycle": queue, "discharge_per_cycle": dis,
        "tail_m_at_cycle_10": max((f for t, f in tail if 9 * C < t <= 10 * C), default=0.0),
        "tail_m_max": max((f for _, f in tail), default=0.0),
        "reach_s": reach,
        "mean_trip_s": {k: mean(v) for k, v in trips.items()},
        "network_vehicle_hours": sum(map(sum, trips.values())) / 3600,
    }


def ci95(xs: list[float]) -> tuple[float, float]:
    # Student t for the replication counts used here; falls back to the normal value for larger n.
    t = {5: 2.776, 10: 2.262, 20: 2.093}.get(len(xs), 1.96)
    return round(st.mean(xs), 2), round(t * st.stdev(xs) / math.sqrt(len(xs)), 2) if len(xs) > 1 else 0.0


def main(cfg_path: str) -> None:
    cfg = json.loads(Path(cfg_path).read_text())
    work = ROOT / "out" / cfg["id"]
    life = Lifecycle()
    for ref in json.loads((ROOT / "data/manifests/datasets.json").read_text())["datasets"]:
        if ref.get("local_path") and sha256(ROOT / ref["local_path"]) != ref["sha256"]:
            raise SystemExit(f"checksum mismatch: {ref['id']}")
    life.to(State.INPUTS_VALIDATED)
    net = build(work)
    n = sumolib.net.readNet(str(net))
    for r in cfg["routes"].values():
        if not n.getShortestPath(n.getEdge(r["from"]), n.getEdge(r["to"]))[0]:
            raise SystemExit(f"no route for {r}")
    life.to(State.NETWORK_VALIDATED)
    life.to(State.READY)
    jobs = [(sc, seed) for sc in cfg["scenarios"] for seed in cfg["seeds"]]
    life.to(State.RUNNING)
    with ThreadPoolExecutor(cfg["workers"]) as ex:
        res = list(ex.map(lambda j: run_one(cfg, net, j[0], j[1], work), jobs))
    life.to(State.COMPLETED)
    out: dict = {"experiment": cfg["id"], "label": "SIMULATED / UNVALIDATED / conditional on assumed demand and signals",
                 "sumo": subprocess.run([sumolib.checkBinary("sumo"), "--version"], capture_output=True, text=True).stdout.split("\n")[0],
                 "inputs": {"config": sha256(Path(cfg_path)), "osm": sha256(OSM), "overrides": sha256(OVERRIDES)},
                 "seeds": cfg["seeds"], "scenarios": {}}
    for sc in cfg["scenarios"]:
        rs = [r for (s, _), r in zip(jobs, res) if s["id"] == sc["id"]]
        steady = [st.mean(r["discharge_per_cycle"][3:]) for r in rs]
        out["scenarios"][sc["id"]] = {
            "discharge_per_cycle": ci95(steady),
            "queue_after_10_cycles": ci95([r["queue_by_cycle"][9] for r in rs]),
            "queue_after_last_cycle": ci95([r["queue_by_cycle"][-1] for r in rs]),
            "tail_m_at_cycle_10": ci95([r["tail_m_at_cycle_10"] for r in rs]),
            "reach_s_median": {k: (st.median(v) if (v := [r["reach_s"][k] for r in rs if r["reach_s"][k] is not None]) else None,
                                   f"{sum(r['reach_s'][k] is not None for r in rs)}/{len(rs)} runs") for k in cfg["landmarks_m"]},
            "mean_trip_s": {k: ci95([r["mean_trip_s"][k] for r in rs]) for k in ("left", "through", "side", "eastbound") if rs[0]["mean_trip_s"][k] is not None},
            "network_vehicle_hours": ci95([r["network_vehicle_hours"] for r in rs]),
            "teleports": sum(r["teleports"] for r in rs),
            "vehicles_unaccounted": sum(r["loaded"] - r["finished"] - r["running_end"] - r["waiting_end"] for r in rs),
        }
    if any(s["vehicles_unaccounted"] or s["teleports"] for s in out["scenarios"].values()):
        life.to(State.FAILED)
    else:
        life.to(State.VERIFIED)
    out["lifecycle"] = [s.value for s in life.history]
    out["lifecycle_note"] = "VERIFIED means vehicle conservation and no teleports. It does not mean empirically validated."
    (work / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
