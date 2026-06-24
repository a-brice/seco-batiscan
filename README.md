# BâtiScan LU

Turn a Luxembourg address into a **sourced pre-assessment dossier** for a building —
its 3D profile from public open data, plus the fire-safety obligations that apply to
it, each backed by an official citation.

> ⚠ **Limitation:** Addresses are limited to the commune of **Bertrange**. This is an MVP/POC — the BATI3D CityGML data for the whole country was too large to host on the server

For the *why* (the SECO problem this solves) and the domain detail (pipeline steps,
rules engine, context fields), see **[DOC.md](./DOC.md)**. This README is the
developer-facing entry point: how to run it, repo layout, and the roadmap.

> **Status: proof of concept.** The logic currently lives in the Jupyter notebook
> `BatiScan_LU.ipynb`. The target deliverable is a **FastAPI + React web app**
> (see [Roadmap](#roadmap)).

---

## Quick start (notebook POC)

Requires Python 3.10+.

```bash
python -m venv env
source env/Scripts/activate   # Windows (Git Bash); use env/bin/activate on Linux/macOS
pip install -r requirements.txt
jupyter lab BatiScan_LU.ipynb
```

The geocoding, WMS cadastre, and map steps work directly against public APIs.
The 3D-profile step needs the **BATI3D CityGML** file for the relevant commune,
expected at:

```
data/act2023v2-bati3d-bertrange/ACT2023v2_bati3d_Bertrange.gml
```

Download the per-commune BD-L-BATI3D 2023 archive from
[`data.public.lu`](https://data.public.lu) and unzip it under `data/`.

Set the target address at the top of the notebook:

```python
ADDRESS  = "10, Rue de Luxembourg, 8077 Bertrange, Luxembourg"
GML_PATH = "data/act2023v2-bati3d-bertrange/ACT2023v2_bati3d_Bertrange.gml"
```

## Repository layout

```
BatiScan_LU.ipynb   POC pipeline: address → geocode → cadastre → 3D profile → sheet
rules.yaml          Fire-safety obligations catalogue (ITM-SST 1501–1504, CGDIS)
requirements.txt    Python dependencies for the notebook
DOC.md              Conceptual doc: problem, solution, pipeline, rules engine
data/               BATI3D CityGML files, per commune (git-ignored, download yourself)
```

> **Note on `rules.yaml`:** this catalogue was produced with the help of an AI
> model, which read the full source legal texts (ITM-SST 1501/1502/1503/1504 and
> the CGDIS residential/mixed-use guide) and distilled them into the structured
> obligations and `when` conditions. It should be reviewed by a domain expert
> against the official texts before any operational use.

## How it works (short version)

1. **Geocode** the address → LUREF (EPSG:2169) + WGS84 (ACT geocoder).
2. **Cadastre** — query the PCN WMS at that point for the parcel.
3. **3D profile** — parse the BATI3D CityGML, match the building under the point,
   compute footprint, height, volume, 3D roof area, estimated storeys.
4. **Unified sheet** — merge cadastre + 3D profile into one record.
5. *(planned)* **Rules engine** — evaluate `rules.yaml` against the building
   profile to list applicable obligations with citations.

Full detail and the data conventions are in [DOC.md](./DOC.md).

## Roadmap

The notebook validates the data pipeline. The production app is being built on
**FastAPI (backend) + React (frontend)** — SECO's stack:

- **Backend (FastAPI):** expose the pipeline as an API (`address → dossier`),
  port the notebook logic into modules (geocoding, WMS, CityGML profiling),
  and wire in the **rules engine** that maps the building profile to `rules.yaml`
  context fields (`categorie_hauteur`, `sous_type`, `regime_*`...) and returns the
  applicable obligations.
- **LLM write-up:** generate the readable dossier with every figure verified
  against the source data.
- **Frontend (React):** address search, interactive map (orthophoto + cadastre),
  building sheet, and the obligations list.
- **PDF export:** a SECO-style deliverable.

## Data sources (public, CC0)

- **ACT geocoder** — `apiv3.geoportail.lu/geocode`
- **WMS Open Data ACT** — `wms.geoportail.lu/opendata` (PCN cadastre, orthophoto)
- **BD-L-BATI3D 2023** (CityGML LOD2.2) — `data.public.lu`
- **ITM-SST 1501/1502/1503/1504** — `itm.public.lu`
