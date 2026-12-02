# View-corridor data provenance

## Official source

| Field | Value |
|---|---|
| Publisher | City of Vancouver Open Data Portal |
| Dataset | `view-cones` (records_count 24) |
| Dataset page / API | https://opendata.vancouver.ca/explore/dataset/view-cones/ · https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/view-cones |
| Version | dataset `modified` = `data_processed` = 2026-11-30T13:34:23+00:00 (from `dataset-metadata.json`) |
| Licence | Open Government Licence - Vancouver |
| Access date (UTC) | see `access-date-utc.txt` (2026-12-01) |
| Files archived here | `dataset-metadata.json`, `view-cones-current.geojson` (full 24-feature export), `v1-default-query.json` |
| SHA-256 | `sha256.txt` |

## The saved snapshot used by the repositories

`vancouver-view-corridor-massing/view_corridor_massing.py` (commit 861b2f3) and
`environmental-massing-agents/viewcone_data.py` (commit 216c0e7) hard-code a fallback polygon labelled
`view_number "J1"`, `"View of Lions from Creekside Park"`:

```
(-123.10297367663784, 49.27516516517493)
(-123.10437817024287, 49.29349287256195)
(-123.09618436291586, 49.29305285529873)
```

## Comparison with the current official dataset (material difference)

| Official record | Description | Matches saved snapshot? |
|---|---|---|
| J1 (object_id 7) | View of Lions from Creekside Park | **No** (same apex; far vertices differ) |
| J2 (object_id 15) | View of Beauty Peak to the west side of Mount Fromme from Creekside Park | **Yes, coordinate-for-coordinate** |

Conclusion: the saved geometry is the official **J2** polygon, labelled in the code, READMEs, portfolio pages and
interview deck as J1 ("View of Lions"). Every published result was computed on the J2 geometry. When the live fetch
succeeds, the code correctly selects the real J1 (its query, `q=view_cone_name:"Creekside Park"&rows=2`, returns J1 and
J2), which is why live re-runs differed. This is a labelling error, not a change in the City's data.

An earlier audit note said the API returned only 2 records. That was the code's own filtered query; the dataset holds 24
corridors, as the READMEs state.

## Effect on reported results (audit runs, `../runs/`)

| Result | On saved snapshot (= official J2) | On official J1 |
|---|---|---|
| View Corridor RQ1 recovery | +39.5% (25,607.5 m² vs 18,360.0 m²) | +41.3% (25,933.7 m²) |
| View Corridor RQ2 GFA spread / floors | 0.02%, 18 to 17 | 0.05%, 17 to 19 |
| EMA H1 seeds reaching 95% HV (random vs NSGA-II, 5 seeds) | 1/5 vs 4/5 | 4/5 vs 5/5 |
| EMA RQ4 r(wind, yield) | -1.000 | -0.911 |
| EMA H3 mean abs. floor error | 0.16 | 0.05 |
| EMA H2 material dominance | 200/200 | 200/200 |

## Status

Per Roman's instruction, nothing has been relabelled or re-reported yet. Recommended wording until he decides: "computed
on the City of Vancouver view-cone record J2 (Creekside Park), captured in the repository; the repository previously
labelled this geometry J1".
