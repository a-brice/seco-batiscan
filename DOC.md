# BâtiScan LU

Turn a Luxembourg address into a **sourced pre-assessment dossier** for a building:
its 3D profile from public data, plus the regulatory obligations that apply to it -
each backed by an official citation.

> Example: *10, Rue de Luxembourg, 8077 Bertrange* - SECO Luxembourg's working address.

---

## The problem

Before any inspection or due-diligence task, SECO professionals manually piece
together two things for a given building:

1. **Its profile** - height, footprint, number of storeys, use, cadastral parcel -
   by jumping across the cadastre, 3D city models, and statistics.
2. **The regulations that apply to it** - scattered across fragmented, multilingual
   legal texts (ITM-SST prescriptions, CGDIS guides, Eurocodes...).

This work is slow, repetitive, and error-prone. The same lookups are redone for
every building, and a missed criterion (e.g. a height threshold that flips a
building from "moyen" to "élevé") changes which obligations apply.

## The solution

**BâtiScan LU** takes a single address as input and produces a pre-assessment
dossier automatically:

1. **Pull the building's 3D profile** from public Luxembourg open data (geocoder,
   cadastre WMS, BATI3D CityGML).
2. **Run a deterministic rules engine** that lists the applicable
   obligations, each with its official citation.
3. **Have an LLM write up the dossier** in readable prose - with every figure
   verified against the source data, so nothing is invented.

The result is a reproducible starting point for an expert, not a black box: every
number is traceable to a public source, and every obligation to a legal article.

---

## Pipeline 
| Step | What it does | Source |
|------|--------------|--------|
| 1. Geocoding | Address → LUREF (EPSG:2169) + WGS84 lon/lat; strips trailing country token | ACT geocoder `apiv3.geoportail.lu` |
| 2. WMS discovery | Reads `GetCapabilities`, finds the cadastre (`PCN`) and orthophoto layers | `wms.geoportail.lu/opendata` |
| 3. Cadastral parcel | `GetFeatureInfo` at the geocoded point → parcel id, section, commune | WMS `PCN` layer |
| 4. 3D building profile | Parses CityGML LOD2.2; matches the building under the point; computes footprint area, perimeter, compactness, height, volume, 3D roof area (Newell), estimated storeys | BD-L-BATI3D 2023 (`data.public.lu`) |
| 5. Unified sheet | Merges cadastre + 3D profile into one record (`fiche`) | - |


## Rules engine

A catalogue of **fire-safety obligations** (prévention incendie), derived from
ITM-SST 1501/1502/1503 (low/medium/high-rise buildings), ITM-SST 1504 (offices),
and the CGDIS residential/mixed-use guide. Each entry carries an `obligation`
written in plain language and a `reference` (text, article, ELI link).

An obligation applies when its `when` condition matches the building context.
Context fields:

- `categorie_hauteur` - `bas` (≤7 m) | `moyen` (7–22 m) | `eleve` (>22 m)
- `sous_type` - `A` / `B` / `C` (meaning depends on category)
- `hauteur_m`, `extinction_automatique`, `construction_biosourcee`,
  `regime_bureaux`, `regime_residentiel_mixte`, `nb_unites_exploitation`

Conditions combine with `all` / `any` and operators like `==`, `in`, `>=`,
`is_true` (e.g. `[categorie_hauteur, in, [bas, moyen]]`).

## Data sources (public, CC0)

- **ACT geocoder** - `apiv3.geoportail.lu/geocode`
- **WMS Open Data ACT** - `wms.geoportail.lu/opendata` (PCN cadastre, orthophoto)
- **BD-L-BATI3D 2023** (CityGML LOD2.2) - `data.public.lu`
- **ITM-SST 1501/1502/1503/1504** - `itm.public.lu`
