# 1. Start with SUMO and one movement

**Question.** What is the smallest experiment that could overturn the project's premise?

**Decision.** Model the westbound left onto southbound Deerfoot in SUMO on real lane geometry, and test whether
the owner's per-cycle numbers are consistent with the claimed queue. Load only westbound traffic.

**Why.** The claim is about one lane at one signal. Loading other movements without counts would add assumed
numbers without adding evidence.

**Limits.** No opposing, ramp or freeway traffic, so the results say nothing about the cost of taking green time
from other movements. That cost decides whether retiming is feasible.

**Reverse this if** counts show the binding constraint is the Deerfoot merge or another movement.
