# BâtiScan LU — backend (FastAPI)

REST API that turns a Luxembourg address into a sourced pre-assessment dossier.
Ports the notebook pipeline (`../BatiScan_LU.ipynb`) into a FastAPI service.

See [`../DOC.md`](../DOC.md) for the domain and [`../PROJECT_STRUCTURE.md`](../PROJECT_STRUCTURE.md)
for the full file inventory.

## Run (dev)

```bash
python -m venv env
source env/Scripts/activate          # Windows (Git Bash); env/bin/activate on Linux/macOS
pip install -r requirements.txt
cp .env.example .env                  # then edit (at least BATISCAN_GML_PATH)
uvicorn app.main:app --reload
```

API docs at <http://localhost:8000/docs>.

The 3D-profile endpoints need the BATI3D CityGML file referenced by
`BATISCAN_GML_PATH`. The LLM write-up is optional: without
`BATISCAN_ANTHROPIC_API_KEY` the dossier is still returned, just without the prose.

## Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET`  | `/health` | Liveness check |
| `GET`  | `/building?address=...` | Geocode + cadastre + 3D profile only |
| `GET`  | `/rules` | The raw obligations catalogue (`rules.yaml`) |
| `POST` | `/dossier` | Full pre-assessment: profile + applicable obligations + LLM write-up |

`POST /dossier` body:

```json
{
  "address": "10, Rue de Luxembourg, 8077 Bertrange, Luxembourg",
  "regime_bureaux": false,
  "regime_residentiel_mixte": true,
  "extinction_automatique": false,
  "construction_biosourcee": false,
  "nb_unites_exploitation": 8
}
```

Only `address` is required; the regime flags refine which obligations apply (they
can't be derived from geometry alone).

## Layout

```
app/
├── main.py        App factory, CORS, router + exception-handler registration
├── config.py      Settings (URLs, GML path, LLM model) via pydantic-settings
├── logging.py     Logging setup (ported from notebook §0)
├── api/           Route modules (building, dossier, rules) + deps
├── schemas/       Pydantic request/response models
├── services/      Pipeline logic: geocoding, wms, citygml, rules_engine, llm, pdf
└── core/          geometry helpers + error types
```
