"""Shared helpers: paired runs on several processor cores, and intervals."""

import csv
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy import stats

from simpy_model import simulate

OUT = Path(__file__).parents[1] / "results"
PILOT_SEED, TEST_SEED = 1000, 2027      # never the same random numbers


_jobs = []


def _start(jobs):
    """Give each worker the job list once, instead of with every run."""
    global _jobs
    _jobs = jobs


def _one(item):
    j, seed, rep = item
    return simulate(*_jobs[j], seed, rep)


def run_all(jobs, reps, seed=TEST_SEED):
    """jobs: list of (cfg, policy). Returns one list of Results per job.
    Replication i faces the same pumps in every job."""
    flat = [(j, seed, i) for j in range(len(jobs)) for i in range(reps)]
    with ProcessPoolExecutor(os.cpu_count(), initializer=_start, initargs=(jobs,)) as pool:
        res = list(pool.map(_one, flat, chunksize=8))
    return [res[i:i + reps] for i in range(0, len(res), reps)]


def with_usual_wait(cfgs, reps=30):
    """Give the selective rule the wait an operator would have seen so far:
    the average under "wait for failure", measured on separate pilot runs."""
    pilots = run_all([(c, "reactive") for c in cfgs], reps, PILOT_SEED)
    return [replace(c, expected_wait=float(np.mean([r.mean_wait for r in res])))
            for c, res in zip(cfgs, pilots)]


def costs(results):
    return np.array([r.cost_usd for r in results]) / 1e6


def mean_ci(x):
    x = np.asarray(x, float)
    return x.mean(), stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))


def write(name, rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
