"""Primary analysis: paired delta NMI over independent UMAP projections, t interval, equivalence decision."""
import math

from scipy import stats

MARGIN = 0.05
PRECISION_FLOOR = 0.025


def decide(deltas, margin=MARGIN, alpha=0.05):
    n = len(deltas)
    mean = sum(deltas) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in deltas) / (n - 1))
    half = stats.t.ppf(1 - alpha / 2, n - 1) * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    if -margin < lo and hi < margin:
        verdict = "tie"
    elif lo > margin:
        verdict = "density better"
    elif hi < -margin:
        verdict = "supercluster better"
    else:
        verdict = "inconclusive"
    return {"n": n, "mean": mean, "sd": sd, "ci95": [lo, hi], "half_width": half,
            "precision_floor_met": half <= PRECISION_FLOOR, "margin": margin, "verdict": verdict}


def mechanism_check(coverage_shipped, coverage_paper):
    """Truncation at 0.1 must give higher density-cluster coverage than 0.2 on every unit."""
    rises = [p > s for s, p in zip(coverage_shipped, coverage_paper)]
    return {"units": len(rises), "units_where_coverage_rises": sum(rises), "holds": all(rises)}


def cohort_half_width(sd, n, alpha=0.05):
    return stats.t.ppf(1 - alpha / 2, n - 1) * sd / math.sqrt(n)
