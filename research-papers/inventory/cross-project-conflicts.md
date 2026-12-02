# Cross-project conflicts and contradictions

Each row: what the sources say, what the audit found, and the most conservative wording a report may use.

| # | Project | Source A says | Audit found | Conservative wording until resolved |
|---|---|---|---|---|
| C1 | View Corridor | README, portfolio, deck: 25,608 m², +39.5%, 0.02%, 18 to 17 floors | Reproduces exactly only on the repo's hard-coded J1 snapshot. Live City data today: 25,933.7 m², +41.3%, 0.05%, 17 to 19 floors | "On the J1 geometry captured in the repository (2026-09 snapshot), ... ; on the City's current record the same method gives ..." Report both. |
| C2 | View Corridor | README: dataset has 24 protected corridors | API v1 query returns `nhits: 2` today | Do not state a corridor count until the dataset/API change is explained. |
| C3 | View Corridor | Fallback is used "if the network call fails" | Fallback is also returned silently when the call succeeds but J1 is absent | Describe the fallback precisely; log which path ran in every analysis manifest. |
| C4 | EMA | README, portfolio, deck: NSGA-II reliability 4/5 vs random 1/5 | True on snapshot; live data gives 5/5 vs 4/5; n = 5 seeds per arm | "In five seeds on one corridor snapshot ... ; the difference did not persist on updated corridor geometry and is not statistically supported at this sample size." |
| C5 | EMA | RQ4 r = -1.000 | Live data: r = -0.911 | Report the snapshot value with the geometry dependence stated. |
| C6 | EMA | Printed refined finding cites "100.6% of reference" | Hard-coded in the script's text; live run measured 100.7% | Generate interpretation text from data, not literals, before quoting it. |
| C7 | EMA | `test_nsga2` 13/13 PASS | 13/13 on snapshot; 12/13 on live data (plurality-material assertion) | Test results are snapshot-conditional. |
| C8 | Zoning | README/portfolio: mocked request-interception and end-to-end tests exist | No test file in the repository | "The deterministic calculation was checked by executing the shipped function on a worked example." Do not claim a test suite. |
| C9 | Zoning | Portfolio: "current base provisions" | Code footer: "may not reflect the current official bylaw" | "A simplified excerpt of R1-1 base provisions as adopted in November 2023." |
| C10 | Zoning | Site check is deterministic, the model only narrates | True in code, but the UI requires an API key before running the deterministic function | State that the deterministic result is gated behind the key in the current UI. |
| C11 | Parametric | README: verified against rectangle and triangle test cases | No test files; audit independently reproduced exact areas | "Independently re-checked in this report" (with the audit script), not "tested in the repository". |
| C12 | Parametric | Portfolio: slider-rounding bug found and fixed | Sliders use 0.1 m steps; no commit records the fix | Omit the bug-fix narrative or mark it unverified. |
| C13 | Parametric, Zoning | README/code: "this lab's own" paper; "the lab's own description" | No source establishes an affiliation | Must not appear in any report; recommend editing the repositories (needs Roman's approval). |
| C14 | EMA | README: pattern "documented in Xun Liu's own NeurIPS 2025 paper" | Citation not yet verified; personal attribution wording | Cite only after verification, without possessive or affiliation wording; subject to Roman's decision (see missing-evidence item D1). |
| C15 | All four non-FeltForm | Portfolio implies reusable public code | No licence in any of the four repositories | Reports cannot state reuse terms until a licence is added. |

## Revisions (2026-12-01, after Roman's decisions)

- **C1/C3 re-diagnosed.** The City's data did not change. The repositories' saved polygon is the official **J2**
  record ("View of Beauty Peak to the west side of Mount Fromme"), coordinate-for-coordinate, mislabelled as J1
  ("View of Lions"). All published View Corridor and EMA numbers are J2 results. Live runs used the real J1. See
  `corridor-provenance/README.md`. Relabelling is **on hold for Roman's decision** (instruction 2: report material
  differences before updating).
- **C2 withdrawn.** The dataset has 24 corridors as stated; the "2" was the code's own Creekside Park filter.
- **C4 resolved by reanalysis.** With 30 seeds per arm (pre-stated plan, seeds 0-4 reproduce the original exactly),
  NSGA-II reached 95% of reference hypervolume in 26/30 vs random 9/30 on the saved geometry (difference +56.7 pp,
  Newcombe 95% CI +32.4 to +72.2, Fisher p < 0.001) and 28/30 vs 18/30 on official J1 (+33.3 pp, CI +12.1 to
  +51.7, p = 0.005). The reliability finding is supported on both geometries; the original strict H1 (faster) is not.
  See `projects/environmental-massing-agents/analysis/derived/stats.md`.
- **C8, C11 resolved.** Tests now exist (Zoning 8 deterministic + 9 interception; Parametric 7), pushed 2026-12-01.
- **C13, C14 resolved.** Affiliation-style wording removed from all four repositories (pushed).
- **C15 resolved.** MIT licences with scope exclusions added and pushed.
- **C10, C12 unchanged** (documented limitations; not changed in the system).
- **MCP tests** re-run with mcp 2.3.0: server 9/9, orchestrator 8/8 (the orchestrator's server subprocess is not
  network-blocked by the harness; the test checks control flow, not values).
- **No Anthropic API key** exists in the shell, user or machine environment, so live model benchmarks for Zoning and
  Parametric cannot run under instruction 4 ("use an existing environment key").
