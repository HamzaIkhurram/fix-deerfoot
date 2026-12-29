"""Explicit lifecycle for one simulation experiment."""
from enum import Enum


class State(Enum):
    DRAFT = "DRAFT"
    INPUTS_VALIDATED = "INPUTS_VALIDATED"
    NETWORK_VALIDATED = "NETWORK_VALIDATED"
    READY = "READY"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    VERIFIED = "VERIFIED"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    INVALIDATED = "INVALIDATED"
    BLOCKED = "BLOCKED"


_S = State
_FORWARD = {
    _S.DRAFT: {_S.INPUTS_VALIDATED, _S.BLOCKED},
    _S.INPUTS_VALIDATED: {_S.NETWORK_VALIDATED},
    _S.NETWORK_VALIDATED: {_S.READY},
    _S.READY: {_S.RUNNING},
    _S.RUNNING: {_S.COMPLETED},
    _S.COMPLETED: {_S.VERIFIED},
    _S.VERIFIED: {_S.PUBLISHED},
    _S.PUBLISHED: set(),
    _S.BLOCKED: {_S.DRAFT},
    _S.FAILED: {_S.DRAFT},
    _S.CANCELLED: {_S.DRAFT},
    _S.INVALIDATED: {_S.DRAFT},
}
_CANCELLABLE = {_S.DRAFT, _S.INPUTS_VALIDATED, _S.NETWORK_VALIDATED, _S.READY, _S.RUNNING, _S.BLOCKED}
_FAILABLE = {_S.DRAFT, _S.INPUTS_VALIDATED, _S.NETWORK_VALIDATED, _S.READY, _S.RUNNING, _S.COMPLETED}
# A changed upstream input invalidates anything that was derived from it.
_INVALIDATABLE = {_S.INPUTS_VALIDATED, _S.NETWORK_VALIDATED, _S.READY, _S.COMPLETED, _S.VERIFIED, _S.PUBLISHED}


def permitted(state: State) -> set[State]:
    out = set(_FORWARD[state])
    if state in _CANCELLABLE:
        out.add(_S.CANCELLED)
    if state in _FAILABLE:
        out.add(_S.FAILED)
    if state in _INVALIDATABLE:
        out.add(_S.INVALIDATED)
    return out


class IllegalTransition(ValueError):
    pass


class Lifecycle:
    def __init__(self) -> None:
        self.history: list[State] = [State.DRAFT]

    @property
    def state(self) -> State:
        return self.history[-1]

    def to(self, new: State) -> None:
        if new not in permitted(self.state):
            raise IllegalTransition(f"{self.state.value} -> {new.value}")
        self.history.append(new)
