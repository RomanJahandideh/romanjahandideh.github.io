# Pre-stated analysis plan: NSGA-II vs random search, 30 seeds per arm

Written 2026-12-01 **before** the 30-seed runs, at Roman's request (decision 3). Not modified after results were seen;
any later change is logged at the bottom with its reason.

## Fixed from the original study (environmental-massing-agents @ 216c0e7, `search_comparison_study.py`)

- Design space, `evaluate_design()`, NSGA-II implementation, Monte Carlo hypervolume: unchanged, imported from the
  repository at the pinned commit.
- Budget: 200 evaluations per run (NSGA-II population 20 x (1 + 9 generations); random: 200 uniform draws).
- Reference: exhaustive 1,080-design grid; reference hypervolume from 200,000 Monte Carlo samples, seed 2.
- Success criterion: running-archive hypervolume (50,000 samples, seed 1, checked every 10 evaluations and at the end)
  reaches >= 0.95 x reference hypervolume within the budget.
- Final hypervolume per run: 200,000 samples, seed 100 + run seed.

## Changed

- Seeds 0-29 per arm (30 independent runs each). Seeds 0-4 reproduce the original five runs exactly, which serves as a
  check that nothing else changed.
- Run on two geometries: **primary** = the repository's saved corridor polygon (identified in the provenance audit as
  official record J2); **sensitivity** = official record J1 as currently published. Both archived with checksums.

## Outcomes and statistics (two-sided, alpha 0.05, no correction: one primary outcome)

1. **Primary**: proportion of seeds reaching the success criterion. Difference in proportions (NSGA-II minus random)
   with a Newcombe hybrid-score 95% CI (Wilson intervals per arm); Fisher's exact test p-value.
2. **Secondary**: final hypervolume as % of reference. Difference in means with a 95% percentile bootstrap CI (10,000
   resamples, seed 12345); Hedges' g with a bootstrap 95% CI; Welch's t for reference.
3. **Secondary**: evaluations to reach the criterion, treating non-reaching runs as censored at > 200. Reported as
   reach counts, median evaluations among reaching runs, and the full seed-level table; no hypothesis test (censoring
   plus coarse 10-evaluation resolution).
4. **Original H1 (strict)**: "fewer evaluations on average to reach the criterion" is evaluated exactly as the original
   script defines it, and reported whatever the result.

## Reporting rules

- Report every seed-level value (CSV) for both arms and both geometries.
- Report negative and null results with the same prominence as positive ones.
- Monte Carlo hypervolume noise: report the standard deviation of the reference hypervolume across 5 independent
  sampling seeds as a noise floor, so differences smaller than it are not over-interpreted.
- The live un-scripted LLM orchestrator is not part of this analysis; NSGA-II is a deterministic stand-in for directed
  search, and no conclusion about LLM agents is drawn from it.

## Change log

(none)
