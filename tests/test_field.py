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
                  life_mean=wells * mean / rho, drill_wells_per_year=0, prep_days=0,
                  horizon=200 * YEAR, warmup=5 * YEAR)
    waits = np.concatenate([simulate(cfg, rep=i).waits for i in range(8)])
    theory = rho / mean * second / (2 * (1 - rho))
    assert waits.mean() == pytest.approx(theory, rel=0.10)


# --- parts added for the shared-rig question ------------------------------
OLD = replace(CFG, recall=0.8, prep_days=0, cost_drilling_delay=False)


@pytest.mark.parametrize("policy, cost", [("reactive", 1166.696), ("interval", 1305.019),
                                          ("alarm", 981.984), ("opportunistic", 999.811)])
def test_new_parts_switched_off_give_the_first_results(policy, cost):
    """Means over 30 runs from the first version of the model."""
    runs = [simulate(OLD, policy, rep=i).cost_usd for i in range(30)]
    assert np.mean(runs) / 1e6 == pytest.approx(cost, abs=0.001)


@pytest.mark.parametrize("prep", [0, 30])
def test_ends_of_the_selective_scale_are_the_other_two_rules(prep):
    cfg = replace(CFG, prep_days=prep)
    for rep in range(3):
        assert (simulate(replace(cfg, selectivity=0), "selective", rep=rep)
                == simulate(cfg, "alarm", rep=rep))
        assert (simulate(replace(cfg, selectivity=1e12), "selective", rep=rep)
                == simulate(cfg, "reactive", rep=rep))


def test_no_failures_means_no_pump_jobs():
    cfg = replace(CFG, life_mean=1e9, life_shape=5)
    r = simulate(cfg)
    assert r.failures == r.repairs == 0 and r.deferred_bbl == 0


def test_drilling_delay_is_free_only_when_switched_off():
    on, off = simulate(CFG), simulate(replace(CFG, cost_drilling_delay=False))
    assert on.drilling_cost > 0 and off.drilling_cost == 0
    assert on.cost_usd - on.drilling_cost == pytest.approx(off.cost_usd)


def test_planning_time_is_the_shortest_possible_wait():
    cfg = replace(CFG, prep_days=30)
    assert min(simulate(cfg).waits) >= 30 - 1e-6


def test_perfect_warnings_have_no_false_replacements():
    cfg = replace(CFG, recall=1, false_alarms_per_year=0)
    r = simulate(cfg, "alarm")
    assert r.preventive > 0 and r.false_preventive == 0


def test_useless_warnings_only_waste_pumps():
    cfg = replace(CFG, recall=0, false_alarms_per_year=0.2)
    r = simulate(cfg, "alarm")
    assert r.preventive > 0 and r.false_preventive == r.preventive


def test_backup_pumps_halve_the_need_for_the_rig():
    cfg = replace(CFG, life_shape=1.0, drill_wells_per_year=0, horizon=60 * YEAR)
    one, two = simulate(cfg), simulate(replace(cfg, backup_wells=cfg.wells))
    assert two.failures / one.failures == pytest.approx(0.5, abs=0.06)


def test_false_alarms_without_the_rig_leave_the_rig_free():
    cfg = replace(CFG, false_alarms_per_year=0.2)
    full = simulate(cfg, "alarm")
    free = simulate(replace(cfg, false_alarms_use_rig=False), "alarm")
    assert free.false_preventive > 0
    assert free.rig_busy_days < full.rig_busy_days
