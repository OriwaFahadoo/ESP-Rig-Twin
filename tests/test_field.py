from dataclasses import replace

import numpy as np
import pytest

from simpy_model import FieldConfig, simulate
from simpy_model.field import POLICIES, YEAR

CFG = FieldConfig.from_yaml()


@pytest.mark.parametrize("policy", POLICIES)
def test_same_seed_gives_same_result(policy):
    assert simulate(CFG, policy, rep=3) == simulate(CFG, policy, rep=3)


@pytest.mark.parametrize("policy", POLICIES)
def test_results_are_physically_possible(policy):
    r = simulate(CFG, policy)
    assert 0 <= r.rig_utilization <= 1 + 1e-9
    assert all(w >= 0 for w in r.waits)
    most = CFG.wells * CFG.oil_rate[1] * (CFG.horizon - CFG.warmup)
    assert 0 < r.deferred_bbl < most


def test_reactive_policy_never_replaces_a_working_pump():
    assert simulate(CFG, "reactive").preventive == 0


def test_alarm_policy_without_alarms_matches_reactive():
    cfg = replace(CFG, recall=0, false_alarms_per_year=0)
    assert simulate(cfg, "alarm") == simulate(cfg, "reactive")


def test_shorter_pump_life_means_more_failures():
    short = replace(CFG, life_mean=CFG.life_mean / 2)
    assert simulate(short).failures > simulate(CFG).failures


def test_unknown_policy_is_rejected():
    with pytest.raises(ValueError):
        simulate(CFG, "magic")


def test_waiting_time_matches_queueing_theory():
    """With no drilling or moves and random failures, the rig is close to an
    M/G/1 queue, whose mean wait is known (Pollaczek-Khinchine)."""
    lo, hi = CFG.workover_days
    mean, second = (lo + hi) / 2, (lo**2 + lo * hi + hi**2) / 3
    rho, wells = 0.6, 2000
    cfg = replace(CFG, platforms=1, wells=wells, life_shape=1.0,
                  life_mean=wells * mean / rho, drill_wells_per_year=0,
                  horizon=200 * YEAR, warmup=5 * YEAR)
    waits = np.concatenate([simulate(cfg, rep=i).waits for i in range(8)])
    theory = rho / mean * second / (2 * (1 - rho))
    assert waits.mean() == pytest.approx(theory, rel=0.10)
