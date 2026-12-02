"""30-seed NSGA-II vs random-search reanalysis (see ANALYSIS_PLAN.md).

Usage: python run_seed_reanalysis.py <path-to-environmental-massing-agents-checkout> <geometry: saved|official_j1> <out_dir>

Imports the study's own functions unchanged. The geometry switch only controls which polygon viewcone_data returns:
'saved' blocks the network so the repository's hard-coded fallback is used; 'official_j1' blocks the network and
injects the official J1 polygon archived in inventory/corridor-provenance/view-cones-current.geojson.
"""
import hashlib
import json
import os
import platform
import sys
import time
import urllib.request

repo, geometry, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
N_SEEDS = int(os.environ.get("N_SEEDS", "30"))
os.makedirs(out_dir, exist_ok=True)
sys.path.insert(0, repo)
os.chdir(repo)


def _blocked(*a, **k):
    raise OSError("network disabled: reproducible run")


urllib.request.urlopen = _blocked

import viewcone_data  # noqa: E402

J1_OFFICIAL = [
    (-123.10297367663784, 49.27516516517493),
    (-123.11177412350047, 49.29267377983227),
    (-123.10991400143487, 49.293028034925634),
]
if geometry == "official_j1":
    _orig = viewcone_data.fetch_view_cone

    def _j1(view_number="J1"):
        rec = _orig(view_number)
        rec = dict(rec)
        rec["polygon_lonlat"] = list(J1_OFFICIAL)
        rec["description"] = "View of Lions from Creekside Park (official J1, archived 2026-12-01)"
        return rec

    viewcone_data.fetch_view_cone = _j1
elif geometry != "saved":
    raise SystemExit("geometry must be 'saved' or 'official_j1'")

import search_comparison_study as S  # noqa: E402
from hypervolume import monte_carlo_hypervolume  # noqa: E402

poly = viewcone_data.fetch_view_cone()["polygon_lonlat"]
poly_sha = hashlib.sha256(json.dumps(poly).encode()).hexdigest()

t0 = time.time()
ref_archive, ref_evals = S.run_reference_grid()
ref_hv = monte_carlo_hypervolume(ref_archive.objectives_list(), S.OBJ_KEYS, n_samples=200_000, seed=2)
noise = [monte_carlo_hypervolume(ref_archive.objectives_list(), S.OBJ_KEYS, n_samples=200_000, seed=s) for s in (3, 4, 5, 6, 7)]
budget = S.BUDGET_POP * (1 + S.BUDGET_GEN)
target = 0.95 * ref_hv

rows = []
for arm in ("random", "nsga2"):
    for seed in range(N_SEEDS):
        if arm == "random":
            archive, traj = S.run_random_baseline(budget, seed=seed)
        else:
            archive, traj = S.run_nsga2_arm(S.BUDGET_POP, S.BUDGET_GEN, seed=seed)
        hv = monte_carlo_hypervolume(archive.objectives_list(), S.OBJ_KEYS, n_samples=200_000, seed=100 + seed)
        reach = S.evals_to_reach(traj, target)
        rows.append({"geometry": geometry, "arm": arm, "seed": seed, "final_hv": hv, "final_pct_ref": 100 * hv / ref_hv,
                     "evals_to_95pct": reach, "reached": reach is not None})
        print(arm, seed, round(100 * hv / ref_hv, 2), reach, flush=True)

with open(os.path.join(out_dir, f"seeds_{geometry}.csv"), "w") as f:
    f.write("geometry,arm,seed,final_hv,final_pct_ref,evals_to_95pct,reached\n")
    for r in rows:
        f.write(f"{r['geometry']},{r['arm']},{r['seed']},{r['final_hv']:.6f},{r['final_pct_ref']:.4f},"
                f"{'' if r['evals_to_95pct'] is None else r['evals_to_95pct']},{int(r['reached'])}\n")

meta = {
    "geometry": geometry, "polygon_lonlat": poly, "polygon_sha256": poly_sha, "n_seeds": N_SEEDS,
    "budget": budget, "ref_evals": ref_evals, "ref_pareto_size": len(ref_archive.members),
    "ref_hv": ref_hv, "ref_hv_noise_samples": noise, "target_hv": target,
    "python": sys.version, "platform": platform.platform(), "runtime_s": round(time.time() - t0, 1),
}
with open(os.path.join(out_dir, f"meta_{geometry}.json"), "w") as f:
    json.dump(meta, f, indent=2)
print("done", geometry, meta["runtime_s"], "s")
