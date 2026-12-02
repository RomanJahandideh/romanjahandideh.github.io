"""Statistics for the 30-seed reanalysis, exactly as pre-stated in ANALYSIS_PLAN.md. Standard library only.

Usage: python analyze_seeds.py <derived_dir>
Writes <derived_dir>/stats.json and <derived_dir>/stats.md. Runs self-tests of every estimator first.
"""
import json
import math
import os
import random
import sys

# ---------------------------------------------------------------- estimators


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def newcombe_diff(k1, n1, k2, n2):
    """Newcombe (1998) method 10 hybrid-score CI for p1 - p2."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p1 - p2
    lo = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    hi = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return d, lo, hi


def _logc(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher_two_sided(a, b, c, d):
    """Fisher's exact test, two-sided (sum of tables no more probable than observed)."""
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    def pmf(x):
        return math.exp(_logc(r1, x) + _logc(r2, c1 - x) - _logc(n, c1))
    p_obs = pmf(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(pmf(x) for x in range(lo, hi + 1) if pmf(x) <= p_obs * (1 + 1e-7)))


def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def hedges_g(x, y):
    nx, ny = len(x), len(y)
    sp = math.sqrt(((nx - 1) * sd(x) ** 2 + (ny - 1) * sd(y) ** 2) / (nx + ny - 2))
    j = 1 - 3 / (4 * (nx + ny) - 9)
    return j * (mean(x) - mean(y)) / sp


def _betacf(a, b, x):
    it, eps, fpmin = 300, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > fpmin else fpmin)
    h = d
    for m in range(1, it + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > fpmin else fpmin)
        c = 1 + aa / c; c = c if abs(c) > fpmin else fpmin
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > fpmin else fpmin)
        c = 1 + aa / c; c = c if abs(c) > fpmin else fpmin
        de = d * c
        h *= de
        if abs(de - 1) < eps:
            break
    return h


def betai(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1 - bt * _betacf(b, a, 1 - x) / b


def welch(x, y):
    vx, vy, nx, ny = sd(x) ** 2, sd(y) ** 2, len(x), len(y)
    se = math.sqrt(vx / nx + vy / ny)
    t = (mean(x) - mean(y)) / se
    df = (vx / nx + vy / ny) ** 2 / ((vx / nx) ** 2 / (nx - 1) + (vy / ny) ** 2 / (ny - 1))
    p = betai(df / 2, 0.5, df / (df + t * t))
    return t, df, p


def bootstrap(x, y, stat, n_boot=10_000, seed=12345):
    rng = random.Random(seed)
    vals = []
    for _ in range(n_boot):
        bx = [x[rng.randrange(len(x))] for _ in x]
        by = [y[rng.randrange(len(y))] for _ in y]
        vals.append(stat(bx, by))
    vals.sort()
    return vals[int(0.025 * n_boot)], vals[int(0.975 * n_boot) - 1]


def median(xs):
    s = sorted(xs)
    n = len(s)
    return float("nan") if n == 0 else (s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2)

# ---------------------------------------------------------------- self-tests (published reference values)


def self_test():
    lo, hi = wilson(1, 5)  # Wilson 95% for 1/5: 0.0362, 0.6245
    assert abs(lo - 0.0362) < 5e-4 and abs(hi - 0.6245) < 5e-4, (lo, hi)
    d, lo, hi = newcombe_diff(56, 70, 48, 80)  # Newcombe (1998) Table II example: 0.2, CI 0.0524 to 0.3339
    assert abs(d - 0.2) < 1e-12 and abs(lo - 0.0524) < 5e-4 and abs(hi - 0.3339) < 5e-4, (d, lo, hi)
    p = fisher_two_sided(3, 1, 1, 3)  # tea tasting: two-sided p = 0.4857
    assert abs(p - 0.4857) < 5e-4, p
    assert abs(betai(2, 3, 0.4) - 0.5248) < 5e-4  # I_0.4(2,3) = 0.5248
    t, df, p = welch([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
    assert abs(t) < 1e-12 and abs(p - 1) < 1e-9
    return True

# ---------------------------------------------------------------- analysis


def analyse(path):
    rows = []
    with open(path) as f:
        next(f)
        for line in f:
            g, arm, seed, hv, pct, ev, reached = line.strip().split(",")
            rows.append({"arm": arm, "seed": int(seed), "pct": float(pct), "evals": int(ev) if ev else None,
                         "reached": reached == "1"})
    rnd = [r for r in rows if r["arm"] == "random"]
    nsg = [r for r in rows if r["arm"] == "nsga2"]
    n1, n0 = len(nsg), len(rnd)
    k1, k0 = sum(r["reached"] for r in nsg), sum(r["reached"] for r in rnd)
    d, dlo, dhi = newcombe_diff(k1, n1, k0, n0)
    x = [r["pct"] for r in nsg]
    y = [r["pct"] for r in rnd]
    md_lo, md_hi = bootstrap(x, y, lambda a, b: mean(a) - mean(b))
    g_lo, g_hi = bootstrap(x, y, hedges_g)
    t, df, pw = welch(x, y)
    e1 = [r["evals"] for r in nsg if r["evals"] is not None]
    e0 = [r["evals"] for r in rnd if r["evals"] is not None]
    strict_h1 = (k1 > k0) and (mean(e1) if e1 else 1e9) <= (mean(e0) if e0 else 1e9)
    return {
        "n_per_arm": [n1, n0],
        "primary_reach": {"nsga2": [k1, n1], "random": [k0, n0], "nsga2_wilson95": wilson(k1, n1),
                          "random_wilson95": wilson(k0, n0), "diff": d, "diff_newcombe95": [dlo, dhi],
                          "fisher_two_sided_p": fisher_two_sided(k1, n1 - k1, k0, n0 - k0)},
        "final_hv_pct_ref": {"nsga2_mean": mean(x), "nsga2_sd": sd(x), "random_mean": mean(y), "random_sd": sd(y),
                             "mean_diff": mean(x) - mean(y), "mean_diff_boot95": [md_lo, md_hi],
                             "hedges_g": hedges_g(x, y), "hedges_g_boot95": [g_lo, g_hi],
                             "welch_t": t, "welch_df": df, "welch_p": pw},
        "evals_to_target": {"nsga2_reached": len(e1), "random_reached": len(e0),
                            "nsga2_median": median(e1), "random_median": median(e0),
                            "nsga2_mean": mean(e1) if e1 else None, "random_mean": mean(e0) if e0 else None},
        "original_h1_strict_confirmed": strict_h1,
    }


def pfmt(p):
    return "< 0.001" if p < 0.001 else f"= {p:.3f}"


def fmt(r, label):
    p, h, e = r["primary_reach"], r["final_hv_pct_ref"], r["evals_to_target"]
    return "\n".join([
        f"### {label}",
        "",
        "| Outcome | NSGA-II | Random | Difference (NSGA-II minus random) |",
        "|---|---|---|---|",
        f"| Reached 95% of reference HV (primary) | {p['nsga2'][0]}/{p['nsga2'][1]} ({100*p['nsga2'][0]/p['nsga2'][1]:.1f}%; Wilson 95% CI {100*p['nsga2_wilson95'][0]:.1f} to {100*p['nsga2_wilson95'][1]:.1f}) | {p['random'][0]}/{p['random'][1]} ({100*p['random'][0]/p['random'][1]:.1f}%; {100*p['random_wilson95'][0]:.1f} to {100*p['random_wilson95'][1]:.1f}) | {100*p['diff']:+.1f} pp (Newcombe 95% CI {100*p['diff_newcombe95'][0]:+.1f} to {100*p['diff_newcombe95'][1]:+.1f}); Fisher exact p {pfmt(p['fisher_two_sided_p'])} |",
        f"| Final HV, % of reference (mean ± SD) | {h['nsga2_mean']:.2f} ± {h['nsga2_sd']:.2f} | {h['random_mean']:.2f} ± {h['random_sd']:.2f} | {h['mean_diff']:+.2f} pp (bootstrap 95% CI {h['mean_diff_boot95'][0]:+.2f} to {h['mean_diff_boot95'][1]:+.2f}); Hedges' g = {h['hedges_g']:.2f} (95% CI {h['hedges_g_boot95'][0]:.2f} to {h['hedges_g_boot95'][1]:.2f}); Welch t({h['welch_df']:.1f}) = {h['welch_t']:.2f}, p {pfmt(h['welch_p'])} |",
        f"| Evaluations to target, reaching runs only (median; mean) | {e['nsga2_median']} ; {e['nsga2_mean']:.1f} (n = {e['nsga2_reached']}) | {e['random_median']} ; {e['random_mean']:.1f} (n = {e['random_reached']}) | not tested (censored, 10-evaluation resolution) |" if e['nsga2_mean'] is not None and e['random_mean'] is not None else "| Evaluations to target | see CSV | see CSV | not tested |",
        f"| Original H1 (strict: reaches more often AND no slower) | | | {'confirmed' if r['original_h1_strict_confirmed'] else 'NOT confirmed'} |",
        "",
    ])


if __name__ == "__main__":
    out = sys.argv[1]
    assert self_test()
    res = {"self_test": "pass"}
    md = ["# 30-seed reanalysis results (generated by analyze_seeds.py; do not edit by hand)", ""]
    for geom, label in (("saved", "Primary: saved corridor polygon (official record J2)"),
                        ("official_j1", "Sensitivity: official record J1")):
        meta = json.load(open(os.path.join(out, f"meta_{geom}.json")))
        r = analyse(os.path.join(out, f"seeds_{geom}.csv"))
        noise = meta["ref_hv_noise_samples"]
        r["reference_hv"] = meta["ref_hv"]
        r["reference_hv_mc_noise_sd_pct"] = 100 * sd(noise) / meta["ref_hv"]
        res[geom] = r
        md.append(fmt(r, label))
        md.append(f"Reference HV {meta['ref_hv']:.6f} (1,080-design grid, Pareto set {meta['ref_pareto_size']}); Monte Carlo noise SD across 5 sampling seeds = {r['reference_hv_mc_noise_sd_pct']:.3f}% of reference.\n")
    json.dump(res, open(os.path.join(out, "stats.json"), "w"), indent=2)
    open(os.path.join(out, "stats.md"), "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))
