"""Deterministic per-cycle queue arithmetic, used as an independent check on SUMO."""


def queue_by_cycle(arrivals: float, capacity: float, cycles: int, start: float = 0.0) -> list[float]:
    """Q(k+1) = max(0, Q(k) + A - S). Vehicles; no storage limit or upstream blocking."""
    q, out = start, []
    for _ in range(cycles):
        q = max(0.0, q + arrivals - capacity)
        out.append(q)
    return out


def cycles_to_reach(distance_m: float, spacing_m: float, arrivals: float, capacity: float) -> float:
    """Cycles until a single-lane standing queue is distance_m long (inf if it never grows)."""
    growth = arrivals - capacity
    return float("inf") if growth <= 0 else distance_m / spacing_m / growth


def movement_capacity_vph(saturation_vph: float, effective_green_s: float, cycle_s: float) -> float:
    return saturation_vph * effective_green_s / cycle_s
