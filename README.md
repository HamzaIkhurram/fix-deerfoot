# Fix Deerfoot

Evidence-first traffic simulation of 32 Avenue NE and Deerfoot Trail, Calgary.

**Validation status: UNVALIDATED.** Nothing here is a recommendation. The road geometry comes from real
data. The demand and signal timing are assumptions, because no public source for them has been obtained.

Start with [STATUS.md](STATUS.md), then the [hypothesis register](docs/research/hypotheses.md).

## Reproduce

Needs [uv](https://docs.astral.sh/uv/) and Python 3.12 or newer. SUMO is installed as a Python package.

```sh
uv sync --locked
uv run pytest -q
PYTHONPATH=src uv run python -m fixdeerfoot.experiment scenarios/exp001/config.json
PYTHONPATH=src uv run python -m fixdeerfoot.experiment scenarios/exp002/config.json
```

Each run writes `out/<experiment>/summary.json`, which should match the `summary.json` beside its config.

## Data

Every source is in [data/manifests/datasets.json](data/manifests/datasets.json) with its licence and limits.

- Contains information licensed under the Open Government Licence – City of Calgary.
- Map data © OpenStreetMap contributors, available under the Open Database Licence (ODbL) 1.0.
