# Five-project audit (Stage 1, read-only)

Audit date: 2026-12-01. Auditor: Claude Code on Roman Jahandideh's machine. All source repositories were cloned
read-only into a scratch folder; nothing in them was modified. Raw run logs are in `runs/`.

## 0. Environment

| Item | State |
|---|---|
| TeX distribution (`latexmk`, `pdflatex`, `pdfinfo`, `kpsewhich`) | **Not installed.** No ACM PDF can be built or page-counted on this machine yet. |
| Python | 3.13.3 in a clean venv; `rhino3dm` 8.35.0, `matplotlib`, `anthropic` installed (`runs/python-deps-freeze.txt`) |
| `mcp` Python package | **Could not be installed** (repeated corrupted download from the package index on this network). EMA's two MCP tests were therefore not re-run. |
| Anthropic API key | Not available to the audit. No model-backed path in any project was executed. |
| Node | 24.16.0 |

## 1. Repository facts

| Project | Remote | Branch | Audited SHA | Commits | Tags/releases | Licence | Last commit |
|---|---|---|---|---|---|---|---|
| Zoning Literacy Assistant | github.com/RomanJahandideh/zoning-literacy-assistant | main | 8362fba | 3 | none | **none** | 2026-09-18 |
| Parametric Massing Generator | github.com/RomanJahandideh/parametric-massing-generator | main | 3f02ca3 | 8 | none | **none** | 2026-09-18 |
| Vancouver View Corridor Massing | github.com/RomanJahandideh/vancouver-view-corridor-massing | main | 861b2f3 | 3 | none | **none** | 2026-09-18 |
| Environmental Massing Agents | github.com/RomanJahandideh/environmental-massing-agents | main | 216c0e7 | 2 | none | **none** | 2026-09-18 |
| FeltForm | github.com/RomanJahandideh/feltform | main | 708623b | 2 | none | MIT | 2026-12-01 |

Code size (lines): Zoning `main.js` 363 + `index.html` 181; Parametric `main.js` 1,099 + `index.html` 319; View Corridor
about 1,000 lines of Python; EMA about 2,400 lines of Python; FeltForm about 9,000 lines of TypeScript plus 77 unit and 12
end-to-end tests.

## 2. Per-project findings

### 2.1 Zoning Literacy Assistant

- **What a person can do live** (site returns HTTP 200): with their own Anthropic key, ask questions answered by a
  three-call retrieve/synthesize/verify pipeline over ten hand-written R1-1 clauses; run a site check. Without a key,
  nothing runs: the site-check button alerts for a key **before** running the purely deterministic `computeFeasibility`
  (`main.js` lines 329-331).
- **Model path**: `claude-haiku-4-5-20251001`, `anthropic-version 2023-06-01`, browser-direct with an assistant `{`
  prefill. Works for Haiku 4.5; would break on newer models that reject prefill.
- **Verified today**: the worked example (10 m x 37 m lot: 162.6 m² footprint, 1 floor at FSR 0.70, 2 floors at 1.00,
  tier "3 to 4 units") reproduced by executing the app's own `computeFeasibility` in Node.
- **Not verifiable from the repository**: the README and portfolio state "mocked request-interception tests" and
  "end-to-end tests with controlled model responses verify ... API-key handling". **No test file exists in the
  repository.** No benchmark, question set, or retrieval ground truth exists.
- **External facts unverified**: the R1-1 numeric thresholds (frontage, lot area, setbacks, FSR 0.70/1.00, 11.5 m/3
  storeys) have not been checked against the official City of Vancouver district schedule in this audit. The code itself
  says the excerpt "may not reflect the current official bylaw"; the portfolio calls it "current".
- **Affiliation wording**: a source comment (`main.js` lines 10-11) refers to "the lab's own description".

### 2.2 Parametric Massing Generator

- **Live** (HTTP 200): sliders, three geometry modes, and plan view work without a key; AI parse, reviewer, refinement and
  urban-block classification need the user's key. Same model and prefill pattern as Zoning.
- **Verified today** (executing the app's own geometry functions in Node): rectangle 20 m x 30 m with per-edge setbacks
  2/3/4/5 gives exactly 288.0000 m²; a 30-40-50 triangle with uniform 2 m setback gives exactly 384.0000 m² (homothety
  check); an oversized setback collapses the polygon to zero vertices. Sliders use 0.1 m steps.
- **Not verifiable from the repository**: "verified against known rectangle and triangle test cases" (README) and the
  slider-rounding bug fix (portfolio). There are no test files, and no commit message mentions the fix.
- **Affiliation wording**: the README says the urban-block classification mirrors an approach "documented for the Urban
  Functional Zoning team in **this lab's own** DigitalFUTURES 2025 workshop paper", and references "Decoding Urban Form".
  This implies an affiliation the reports must not assert.
- No extraction benchmark, reviewer-detection study or model-run log exists.

### 2.3 Vancouver View Corridor Massing

- No web app; Python scripts plus a `.3dm`. All three scripts re-run successfully.
- `test_geometry.py`: all checks PASS.
- **Data drift (major).** `fetch_view_cone()` prefers the live City of Vancouver API and falls back to a hard-coded
  copy. The **live J1 polygon has changed**: same apex, different far vertices; and the API now returns 2 records
  (`nhits: 2`) where the README states 24 corridors.
  - On the **hard-coded snapshot** (network blocked): flat cap 10 floors / 18,360.0 m²; precise 18 floors / 25,607.5 m²;
    **+39.5%**; orientation spread **0.02%**, floors 18 to 17. Exactly the README, portfolio and deck figures.
  - On **today's live data**: precise 25,933.7 m², **+41.3%**; spread **0.05%**; floors 17 to **19** (19 at 45 degrees).
  - The qualitative findings (about 40% recovery; near rotation invariance with a stable 73.9% discrete/continuous
    ratio) hold on both geometries. The specific numbers depend on which corridor snapshot is used.
- A silent fallback path exists: if the live call succeeds but J1 is missing from the returned page, the function
  returns the fallback **without** printing anything.
- `BASE_ELEV_M = 40.0` and `SLOPE = 0.5` are explicit placeholders, not official limits (stated honestly in the README).
- Grasshopper `extrude_polygon_brep` and `ai_directed_recommendation.py` were **not executed** (stated in the README).

### 2.4 Environmental Massing Agents

- Re-run on the frozen corridor snapshot (network blocked): `test_physics` 22/22, `test_hypervolume` 6/6, `test_nsga2`
  13/13 PASS; **all five result JSON files are byte-identical to the committed ones.** The published results are
  reproducible on the snapshot.
- Re-run on **today's live corridor**: `test_nsga2` **fails 1 check** (mass timber no longer the plurality material in the
  free-search archive); and three findings change:

  | Finding | Snapshot (published) | Live data today |
  |---|---|---|
  | H1 reliability: seeds reaching 95% of reference HV (random vs NSGA-II) | **1/5 vs 4/5** | **4/5 vs 5/5** |
  | Mean evaluations to 95% (random vs NSGA-II) | 70 vs 142 | 72 vs 114 |
  | H3 mean absolute floor error (19 orientations) | 0.16 | 0.05 (max error 1 in both) |
  | RQ4 r(wind, yield) on the Pareto set | -1.000 | **-0.911** |
  | H2 material dominance | 200/200 | 200/200 |

- The headline "reliability advantage" (4/5 vs 1/5) is therefore **fragile**: it disappears under a change of corridor
  geometry, and with 5 seeds per arm it is not statistically supportable in either case. H1 strict (fewer evaluations)
  is unsupported in both runs.
- Part of the script's printed interpretation is **hard-coded text** (it still says "100.6% of reference" when the live
  run measured 100.7%).
- Live un-scripted LLM orchestration (`orchestrator.py`, model `claude-sonnet-5`) was **never executed**; only a scripted
  stand-in was tested (README is honest about this). MCP tests not re-run here (see 0).
- README describes the integration pattern as "documented in **Xun Liu's own** NeurIPS 2025 paper" and cites
  "Liu & Tian, NeurIPS 2025 Creative AI Track" (OpenReview PDF). The citation itself is unverified by this audit.

### 2.5 FeltForm

- Built in this session; re-verified today at the pushed commit: lint clean, type-check clean, 77 unit/component tests,
  12 Playwright/axe tests passing locally; GitHub Actions run for 708623b succeeded (quality, e2e, deploy).
- No participant study; fictional site; uncalibrated proxies (stated in code, UI and docs).
- All literature references in `docs/source-verification.md` are marked "to verify"; none is verified yet.

## 3. Interview deck consistency

The Performance Provenance Atlas (`src/data/evidence.ts`) uses the snapshot numbers (39.5%, 25,608 m², 0.02%, 4/5 vs 1/5,
200/200, 162.6 m²). It is consistent with the repositories, but inherits the data-drift caveat above.
`src/data/citations.ts` holds 36 citation records, several with DOIs already resolved; many are publications by the
interview lab, which matters for the decision in `consolidated-missing-evidence.md`.

## 4. Can each project truthfully support a 34-page report now?

| Project | Verdict | Why |
|---|---|---|
| Environmental Massing Agents | **Not yet; plausible after fixes** | Strongest computational core, but the headline result must be re-analysed (more seeds, pinned snapshot, both geometries) and live-agent claims stay out. Needs about 40+ verified references. |
| FeltForm | **Not yet; plausible after references** | Large verified system and a full draft protocol; needs the bibliography verified and TeX. |
| Vancouver View Corridor Massing | **No: shorter report** | Two research questions on about 1,000 lines; a truthful, non-repetitive report is roughly 12-18 pages. 34 pages would require padding. |
| Parametric Massing Generator | **No: shorter report, blocked** | No tests or benchmark exist; the "completed technical evaluation" the brief asks for would have to be built and run (needs an API key and model-run logging). |
| Zoning Literacy Assistant | **No: shorter report, blocked** | Same as Parametric: no tests, no question set, no ground truth; a benchmark must be built and run with an API key before any evaluation section can exist. |

Status label for any of these reports: `Extended technical report — not peer reviewed`; for the three marked "No":
`NOT READY FOR 34-PAGE RELEASE`.
