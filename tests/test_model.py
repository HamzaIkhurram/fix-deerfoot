import math

import pytest

from fixdeerfoot.lifecycle import IllegalTransition, Lifecycle, State
from fixdeerfoot.queue_model import cycles_to_reach, movement_capacity_vph, queue_by_cycle


def test_owner_numbers_give_80_after_ten_cycles():
    assert queue_by_cycle(15, 7, 10)[-1] == 80


def test_twelve_per_cycle_only_slows_growth():
    assert queue_by_cycle(15, 12, 10)[-1] == 30


@pytest.mark.parametrize("a,s,expected", [(0, 7, 0), (5, 7, 0), (15, 15, 0), (15, 0, 150)])
def test_zero_below_at_capacity_and_zero_green(a, s, expected):
    assert queue_by_cycle(a, s, 10)[-1] == expected


def test_queue_drains_but_never_goes_negative():
    assert queue_by_cycle(0, 7, 3, start=10) == [3, 0, 0]


def test_cycles_to_reach():
    assert cycles_to_reach(600, 7.5, 15, 7) == 10
    assert math.isinf(cycles_to_reach(600, 7.5, 7, 7))


def test_capacity_units():
    assert movement_capacity_vph(1800, 16, 120) == 240


def test_lifecycle_happy_path_and_guards():
    life = Lifecycle()
    with pytest.raises(IllegalTransition):
        life.to(State.RUNNING)
    for s in (State.INPUTS_VALIDATED, State.NETWORK_VALIDATED, State.READY, State.RUNNING, State.COMPLETED, State.VERIFIED):
        life.to(s)
    life.to(State.INVALIDATED)
    with pytest.raises(IllegalTransition):
        life.to(State.PUBLISHED)
    life.to(State.DRAFT)
