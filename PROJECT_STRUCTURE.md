# Project structure

## Planned web app — files to be created

The POC will be ported to SECO's stack (**FastAPI + React**). 

### Backend — FastAPI (`backend/`)

```
backend/
├── requirements.txt                 Project dependancies 
├── README.md                      Backend-specific run/dev notes
├── .env.example                   Template for env vars (API URLs, LLM key, data path)
├── Dockerfile                     Container image for the API
├── rules.yaml                     Obligations catalogue (moved/shared from repo root)
│
├── app/
│   ├── __init__.py
│   ├── main.py                    FastAPI app factory, router registration, CORS
│   ├── config.py                  Settings (geocoder/WMS URLs, timeouts, GML path, LLM key)
│   ├── logging.py                 Logging setup (ported from notebook §0)
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes_dossier.py      POST /dossier  (address → full pre-assessment)
│   │   ├── routes_building.py     GET /building   (geocode + cadastre + 3D profile only)
│   │   ├── routes_rules.py        GET /rules      (list/inspect obligations catalogue)
│   │   └── deps.py                Shared dependencies (settings, service injection)
│   │
│   ├── schemas/                   Pydantic request/response models
│   │   ├── __init__.py
│   │   ├── address.py             AddressIn, GeocodeResult
│   │   ├── building.py            Building, BuildingMetrics (ported from notebook §0)
│   │   ├── parcel.py              Cadastral parcel (PCN GetFeatureInfo result)
│   │   ├── rules.py               Obligation, Reference, RuleContext
│   │   └── dossier.py             Dossier (unified sheet + obligations + write-up)
│   │
│   ├── services/                  Business logic — one module per notebook stage
│   │   ├── __init__.py
│   │   ├── geocoding.py           ← notebook §1 (normalize_address, geocode)
│   │   ├── wms.py                 ← notebook §2–3 (layers, GetFeatureInfo, parse_gml)
│   │   ├── citygml.py             ← notebook §4 (parse_citygml, profile_building, geometry)
│   │   ├── rules_engine.py        Maps building profile → context fields → evaluates when/all/any
│   │   ├── llm.py                 Dossier write-up; verifies every figure against source data
│   │   └── pdf.py                 PDF export of the dossier (SECO-style deliverable)
│   │
│   └── core/
│       ├── __init__.py
│       ├── geometry.py           Newell area, ring extraction, LUREF transform helpers
│       └── errors.py             API exception types + handlers
│
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_geocoding.py
    ├── test_citygml.py
    ├── test_rules_engine.py        Condition evaluation (all/any, operators, thresholds)
    └── test_dossier.py             End-to-end address → dossier
```

**Key new piece vs. the notebook:** `services/rules_engine.py` — it derives the
`rules.yaml` context fields (`categorie_hauteur`, `sous_type`, `regime_*`, ...) from
`BuildingMetrics` + parcel data, then evaluates each obligation's `when` block.

### Frontend — React (`frontend/`)

Vite + React + TypeScript.

```
frontend/
├── package.json                   Dependencies + scripts
├── vite.config.ts                 Vite + dev proxy to the FastAPI backend
├── tsconfig.json                  TypeScript config
├── .env.example                   VITE_API_BASE_URL etc.
├── index.html                     App entry HTML
│
├── public/                        Static assets (favicon, SECO logo)
│
└── src/
    ├── main.tsx                   React root render
    ├── App.tsx                    Layout + routing
    ├── index.css                  Global styles
    │
    ├── api/
    │   ├── client.ts              Fetch wrapper / base URL
    │   └── dossier.ts             Calls POST /dossier, GET /building
    │
    ├── types/
    │   └── dossier.ts             TS types mirroring backend schemas
    │
    ├── hooks/
    │   └── useDossier.ts          Data-fetching hook (loading/error/result state)
    │
    ├── components/
    │   ├── AddressSearch.tsx      Address input + submit
    │   ├── MapView.tsx            Orthophoto + cadastre WMS layers + marker (Leaflet)
    │   ├── BuildingSheet.tsx      The unified profile (area, height, volume, storeys...)
    │   ├── ObligationsList.tsx    Applicable obligations grouped by domain
    │   ├── ObligationCard.tsx     One obligation: text + legal citation/ELI link
    │   ├── DossierView.tsx        LLM write-up of the dossier
    │   └── ExportButton.tsx       Trigger PDF export
    │
    └── pages/
        └── Home.tsx               Search → results screen
```
