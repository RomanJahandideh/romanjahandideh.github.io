# Consolidated missing-evidence request

One request covering all five reports. Items are grouped by who must act. Nothing below can be invented to fill a gap;
if an item stays unresolved, the affected section is shortened or the report is marked `NOT READY FOR 34-PAGE RELEASE`.

## A. Decisions only Roman can make

| ID | Decision | Why it blocks | Options |
|---|---|---|---|
| D1 | May the reports cite publications by the interview lab or Professor Liu (e.g. Liu & Tian, NeurIPS 2025, the deck's lab papers)? | You asked that the interview lab's name not appear publicly. Citing their papers names Liu, and the EMA and View Corridor READMEs build on that work. | (a) cite as ordinary references, no lab name or affiliation; (b) exclude entirely and describe the MCP/Grasshopper prior work generically (weaker related work). |
| D2 | Which corridor geometry is canonical for View Corridor and EMA? | Published numbers hold only on the 2026-09 snapshot; several EMA findings change on live data. | (a) pin the snapshot as the dataset of record and report live as a sensitivity check (recommended); (b) re-baseline on live data and update the README, portfolio and deck. |
| D3 | Approve new computation for EMA: re-run the search comparison with more seeds (for example 30 per arm) on both geometries, with a pre-stated analysis? | Five seeds cannot support the reliability claim. New runs are honest evidence, but they change what the portfolio says. | approve / decline (then the report states H1 as inconclusive). |
| D4 | Approve building and running model-based benchmarks for Zoning and Parametric? | The brief's "completed technical evaluation" does not exist for either. It needs real API calls. | approve with a budget and your key in a local `.env` (never committed) / decline (reports become system descriptions plus planned evaluation, about 10-14 pages each). |
| D5 | Fix the source repositories? (add licences; remove "this lab's own" / "the lab's own" wording; make the corridor fallback explicit; generate the EMA interpretation text from data; add the claimed tests to Zoning and Parametric) | Reports must describe the code at a stated commit; the reports cannot claim things the repos contradict. | approve per repository / leave as is and document the conflicts. |
| D6 | Accept shorter reports for View Corridor, Zoning and Parametric instead of 34 pages? | The brief forbids padding; the audit estimates about 12-18 truthful pages for View Corridor. | accept shorter, publicly labelled reports / hold them back until more evidence exists. |
| D7 | Licence choice for the four unlicensed repositories | Reproducibility and artefact-availability sections need reuse terms. | MIT (as FeltForm) / other / none (state "all rights reserved"). |

## B. Things only Roman can supply

| ID | Item | Used for |
|---|---|---|
| S1 | Your exact author line: name as published, preferred affiliation for these reports (or "Independent researcher"), ORCID if any, email to print | Title pages; CITATION.cff |
| S2 | Date or source of the hard-coded J1 snapshot (when it was fetched; any saved API response) | Dataset provenance for View Corridor and EMA |
| S3 | Official City of Vancouver R1-1 district schedule you used (PDF or URL plus version date), if you have it | Verifying the external R1-1 facts in Zoning and Parametric |
| S4 | Anthropic API key for local benchmark runs (only if D4 is approved), plus a spending cap | Zoning and Parametric evaluations |
| S5 | Any existing test files, logs or screenshots behind the "tested" claims (C8, C11, C12) that were not committed | Restoring claims that are currently unverifiable |
| S6 | The interview deck slides (PDF) if they differ from the Atlas repository | Cross-checking claims |
| S7 | Acknowledgements you want printed (only real ones) | Acknowledgements sections |

## C. Environment and infrastructure (Claude can do once approved)

| ID | Item | Status |
|---|---|---|
| E1 | Install a TeX distribution with a current `acmart`, `latexmk` and `pdfinfo` (for example MiKTeX or TeX Live, a multi-GB install) | Not installed; nothing can be compiled or page-counted |
| E2 | Retry installing the `mcp` package (another network or a pinned wheel) to re-run EMA's two MCP tests | Blocked by corrupted downloads |
| E3 | Verify about 40-80 references per report against publisher records (DOI resolution) | Not started; none verified yet |
| E4 | Verify NASA-TLX and UMUX-Lite wording, scoring and permissions before any instrument text is printed | Not started |
| E5 | Re-fetch and archive the current City J1 record with a timestamp and checksum | Partly done (live coordinates captured in the audit logs) |

## D. Proposed order once A is answered

1. Install TeX (E1) and build one compiled skeleton.
2. Environmental Massing Agents, after D2/D3.
3. Vancouver View Corridor Massing (shorter, after D2/D6).
4. FeltForm (after E3/E4).
5. Zoning Literacy Assistant and Parametric Massing Generator only if D4 is approved; otherwise shorter
   system-description reports, clearly labelled.
6. Portfolio download cards only for reports that pass every gate.
