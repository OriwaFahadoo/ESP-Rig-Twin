"""First version of the study: compare rig policies and sweep prediction quality.

Kept for the record, with the parts added later switched off (planning time,
cost of drilling delay). The current study is analysis/experiments.py.

Run from the repository root:  python -m analysis.compare
Writes results/policies.csv, results/sweep.csv and results/sweep.png.
"""

import csv
from dataclasses import replace
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from simpy_model import FieldConfig, simulate

POLICIES = ("reactive", "interval", "alarm", "opportunistic")

REPS = 30
OUT = Path(__file__).parents[1] / "results"


def mean_ci(x):
    x = np.asarray(x, float)
    return x.mean(), stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))


def runs(cfg, policy):
    return [simulate(cfg, policy, rep=i) for i in range(REPS)]


def write(name, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    cfg = FieldConfig.from_yaml(recall=0.8, prep_days=0, cost_drilling_delay=False,
                                drilling_first=False, warning_spread=0, warning_expiry=0)
    base = runs(cfg, "reactive")
    base_cost = np.array([r.cost_usd for r in base]) / 1e6

    rows = []
    for policy in POLICIES:
        res = base if policy == "reactive" else runs(cfg, policy)
        row = {"policy": policy}
        for name, get in {
            "cost_musd": lambda r: r.cost_usd / 1e6,
            "deferred_mbbl": lambda r: r.deferred_bbl / 1e6,
            "failures": lambda r: r.failures,
            "preventive_workovers": lambda r: r.preventive,
            "wait_days": lambda r: r.mean_wait,
            "rig_utilization": lambda r: r.rig_utilization,
            "drilling_delay_days": lambda r: np.mean(r.drill_waits) if r.drill_waits else 0,
        }.items():
            m, ci = mean_ci([get(r) for r in res])
            row[name], row[name + "_ci95"] = round(m, 3), round(ci, 3)
        rows.append(row)
        print(f"{policy:14s} cost {row['cost_musd']:7.0f} ± {row['cost_musd_ci95']:3.0f} M USD   "
              f"wait {row['wait_days']:5.1f} d   drilling delay {row['drilling_delay_days']:5.0f} d")
    write("policies.csv", rows)

    recalls, rates, rows = [0, 0.25, 0.5, 0.75, 1.0], [0.0, 0.1, 0.3], []
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2), sharex=True)
    for rate, colour in zip(rates, ["#0b6e4f", "#1f5fa8", "#c2571a"]):
        saving, delay = [], []
        for recall in recalls:
            res = runs(replace(cfg, recall=recall, false_alarms_per_year=rate), "alarm")
            s = mean_ci(base_cost - [r.cost_usd / 1e6 for r in res])   # paired by replication
            d = mean_ci([np.mean(r.drill_waits) if r.drill_waits else 0 for r in res])
            saving.append(s)
            delay.append(d)
            rows.append({"recall": recall, "false_alarms_per_pump_year": rate,
                         "saving_musd": round(s[0], 2), "saving_ci95": round(s[1], 2),
                         "drilling_delay_days": round(d[0], 1), "drilling_delay_ci95": round(d[1], 1)})
        for ax, data in ((left, saving), (right, delay)):
            m, ci = np.array(data).T
            ax.plot(recalls, m, marker="o", color=colour, label=f"{rate:g}")
            ax.fill_between(recalls, m - ci, m + ci, color=colour, alpha=0.15, lw=0)
    write("sweep.csv", rows)
    left.axhline(0, color="#444", lw=1)
    left.set(title="Saving compared with reactive repair", ylabel="Million USD over 9 years")
    right.set(title="Average delay to drilling jobs", ylabel="Days")
    for ax in (left, right):
        ax.set_xlabel("Share of failures predicted")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.25)
    left.legend(title="False alarms per pump-year", frameon=False)
    fig.suptitle("Illustrative only: uncalibrated inputs, drilling delay not costed", fontsize=10, color="#555")
    fig.tight_layout()
    fig.savefig(OUT / "sweep.png", dpi=140)


if __name__ == "__main__":
    main()
