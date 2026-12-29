"""Build the SUMO network: OSM extract + evidence-based lane overrides + assumed signal plans."""
import gzip
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import sumolib

ROOT = Path(__file__).resolve().parents[2]
OSM = ROOT / "data/raw/osm_32ave_20261229.osm.xml.gz"
OVERRIDES = ROOT / "data/overrides_32ave.json"

LOST_S = 6  # 4 s amber + 2 s all-red after each of the three phases (class D assumption)


def _set_tags(way: ET.Element, tags: dict[str, str]) -> None:
    have = {t.get("k"): t for t in way.findall("tag")}
    for k, v in tags.items():
        if k in have:
            have[k].set("v", v)
        else:
            ET.SubElement(way, "tag", k=k, v=v)


def apply_overrides(root: ET.Element, overrides: list[dict]) -> None:
    ways = {w.get("id"): w for w in root.findall("way")}
    nodes = {n.get("id"): n for n in root.findall("node")}
    for o in overrides:
        way = ways[o["way"]]
        if "set" in o:
            _set_tags(way, o["set"])
            continue
        # Split a westbound way where it crosses split_lon; tags apply to the western part.
        refs, cut = way.findall("nd"), o["split_lon"]
        lon = [float(nodes[r.get("ref")].get("lon")) for r in refs]
        i = next(i for i in range(len(refs) - 1) if lon[i] > cut >= lon[i + 1])
        a, b = nodes[refs[i].get("ref")], nodes[refs[i + 1].get("ref")]
        f = (lon[i] - cut) / (lon[i] - lon[i + 1])
        lat = float(a.get("lat")) * (1 - f) + float(b.get("lat")) * f
        new = ET.Element("node", id="-1", lat=f"{lat:.7f}", lon=str(cut), version="1")
        root.insert(list(root).index(b), new)
        west = ET.Element("way", id=o["way"] + "9999", version="1")
        ET.SubElement(west, "nd", ref="-1")
        for r in refs[i + 1:]:
            way.remove(r)
            west.append(r)
        way.insert(i + 1, ET.Element("nd", ref="-1"))
        for t in way.findall("tag"):
            ET.SubElement(west, "tag", k=t.get("k"), v=t.get("v"))
        _set_tags(west, o["set_after"])
        root.insert(list(root).index(way) + 1, west)


def build(out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    root = ET.fromstring(gzip.decompress(OSM.read_bytes()))
    apply_overrides(root, json.loads(OVERRIDES.read_text())["overrides"])
    osm, net = out / "patched.osm.xml", out / "32ave.net.xml"
    ET.ElementTree(root).write(osm, encoding="utf-8", xml_declaration=True)
    subprocess.run(
        [sumolib.checkBinary("netconvert"), "--osm-files", str(osm), "-o", str(net),
         "--proj", "+proj=utm +zone=11 +datum=WGS84", "--geometry.remove", "--ramps.guess",
         "--junctions.join", "--junctions.join-dist", "12", "--tls.guess-signals",
         "--tls.discard-simple", "--tls.join", "--no-turnarounds", "--output.street-names",
         "--output.original-names", "--no-warnings"],
        check=True, capture_output=True, text=True)
    return net


def signal_plans(net_path: Path, out: Path, cycle_s: int, side_green_s: int,
                 left_green_s: int, left_green_overrides: dict[str, int]) -> Path:
    """Three-phase fixed plans for every signal on 32 Avenue: through, protected left, side road.

    These are ASSUMED plans. No Calgary timing sheet was available.
    """
    net = sumolib.net.readNet(str(net_path), withPrograms=True)
    root = ET.Element("additional")
    for tls in net.getTrafficLights():
        links, approach = {}, {}
        for a, b, i in tls.getConnections():
            approach[i] = a.getEdge().getID()
            main = a.getEdge().getName() == "32 Avenue NE"
            d = a.getConnection(b).getDirection()
            links[i] = "side" if not main else ("left" if d in "lL" else "through")
        if "through" not in links.values():
            continue
        left = left_green_overrides.get(tls.getID(), left_green_s) if "left" in links.values() else 0
        greens = {"left": left, "side": side_green_s if "side" in links.values() else 0}
        used = sum(g + LOST_S for g in greens.values() if g)
        greens["through"] = cycle_s - used - LOST_S
        if greens["through"] < 10:
            raise ValueError(f"no feasible through green at {tls.getID()}: {greens}")
        tl = ET.SubElement(root, "tlLogic", id=tls.getID(), type="static", programID="assumed", offset="0")
        n = max(links) + 1
        for group in ("left", "through", "side"):
            if not greens[group]:
                continue
            on = {i for i, g in links.items() if g == group}
            # At ramp terminals and T intersections only one approach turns left, so its own
            # through lanes run with the protected left and stay green into the through phase.
            left_from = {approach[i] for i, g in links.items() if g == "left"}
            overlap = {i for i, g in links.items() if g == "through" and approach[i] in left_from} \
                if group == "left" and len(left_from) == 1 else set()
            for dur, ch in ((greens[group], "G"), (4, "y"), (2, "r")):
                ET.SubElement(tl, "phase", duration=str(dur), state="".join(
                    ch if i in on else "G" if i in overlap else "r" for i in range(n)))
    path = out / f"signals_{'_'.join(str(v) for v in left_green_overrides.values())}.add.xml"
    ET.ElementTree(root).write(path)
    return path
