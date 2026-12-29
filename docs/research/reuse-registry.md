# Reuse registry

| Capability | Selected | Licence | Considered | Custom code that remains |
|---|---|---|---|---|
| Microscopic simulation | Eclipse SUMO 1.29.0 (PyPI `eclipse-sumo`) | EPL-2.0 | UXsim, MATSim, AequilibraE: network-scale tools that do not model lane-level signal queues. From general knowledge; source not inspected | None |
| Network generation | SUMO `netconvert` on OSM | EPL-2.0 | Hand-drawn network: rejected, real geometry exists | Lane overrides and one way split |
| Signal plans | SUMO `tlLogic` format | EPL-2.0 | netconvert's guessed plans: rejected, the experiment must set green time | Small phase generator |
| Network queries | `sumolib` | EPL-2.0 | – | None |
| Queue check | Standard recursion | – | – | Six lines, kept separate from SUMO on purpose |
| Lifecycle states | Python `enum` | PSF | State-machine libraries: unnecessary for one linear workflow | Transition table |

## Not done

Upstream source review of SUMO and the alternatives was not possible in this session: GitHub access was limited
to this repository. For the same reason Ponytail and a reverse-engineering skill were not inspected or installed.
