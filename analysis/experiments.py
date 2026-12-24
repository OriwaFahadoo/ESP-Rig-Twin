"""All experiments of the study. Run from the repository root:

    python -m physics.clocks         # writes params/pump_lives.csv
    python -m analysis.experiments   # writes results/*.csv, about 10 minutes
    python -m analysis.figures       # draws results/*.png

Every comparison uses the same pumps for every rule and gives a 95% confidence
interval on the difference. Settings are chosen on pilot runs with other
random numbers. All inputs are uncalibrated.
"""

import sys
from dataclasses import replace

import numpy as np
from scipy.optimize import brentq

from analysis.common import (PILOT_SEED, costs, mean_ci, run_all, with_usual_wait, write)
from physics.clocks import ClockInputs, pump_lives, read_lives
from simpy_model import FieldConfig
from simpy_model.field import act_or_wait

REPS, TUNE_REPS = 100, 50
FALSE_ALARMS = (0, 0.03, 0.1, 0.2, 0.3)
WARNING_DAYS = (10, 30, 60, 90, 120)
SCALE = (0, 0.25, 0.5, 1, 2, 4, 1e12)     # 0 = act on every warning, 1e12 = wait
RULES = ("reactive", "alarm", "selective")
NAMES = {"reactive": "wait", "alarm": "act on every warning", "selective": "selective"}


def base():
    """Pump lives come from the two failure clocks."""
    lives = np.array(read_lives())
    cfg = FieldConfig.from_yaml()
    return replace(cfg, life_table=tuple(lives * cfg.life_mean / lives.mean()))


def at_random(cfg):
    return replace(cfg, life_table=(), life_shape=1.0)


def best_rule(cost):
    """Cheapest rule, and whether it is clearly cheaper than each other rule.
    Where the selective rule makes exactly the same choices as one of the
    other two, it is that rule, and only the two are compared."""
    if any(np.array_equal(cost["selective"], cost[k]) for k in cost if k != "selective"):
        cost = {k: v for k, v in cost.items() if k != "selective"}
    order = sorted(cost, key=lambda k: cost[k].mean())
    for other in order[1:]:
        m, ci = mean_ci(cost[other] - cost[order[0]])
        if m - ci <= 0:
            return order[0], "too close to call"
    return order[0], order[0]


def three_rules(cfgs, labels, reps=REPS):
    cfgs = with_usual_wait(cfgs)
    res = run_all([(c, p) for c in cfgs for p in RULES], reps)
    rows = []
    for i, (cfg, label) in enumerate(zip(cfgs, labels)):
        r = dict(zip(RULES, res[3 * i:3 * i + 3]))
        cost = {NAMES[p]: costs(r[p]) for p in RULES}
        cheapest, clear = best_rule(cost)
        row = dict(label, wait_cost_musd=round(cost["wait"].mean(), 1))
        for p, tag in (("alarm", "act"), ("selective", "selective")):
            m, ci = mean_ci(cost["wait"] - cost[NAMES[p]])
            row[f"{tag}_saves_musd"], row[f"{tag}_ci95"] = round(m, 1), round(ci, 1)
        for p, tag in (("reactive", "wait"), ("alarm", "act"), ("selective", "selective")):
            row[f"rig_use_{tag}"] = round(np.mean([x.rig_utilization for x in r[p]]), 3)
        row["usual_wait_days"] = round(cfg.expected_wait, 1)
        row["cheapest"], row["verdict"] = cheapest, clear
        rows.append(row)
    return rows


def decision_map():
    cfgs, labels = [], []
    for kind in ("clocks", "random"):
        for f in FALSE_ALARMS:
            for days in WARNING_DAYS:
                c = replace(base(), false_alarms_per_year=f, alarm_horizon=days)
                cfgs.append(c if kind == "clocks" else at_random(c))
                labels.append({"failures": kind, "false_alarms_per_pump_year": f,
                               "warning_days": days})
    write("decision_map.csv", three_rules(cfgs, labels))

    # The whole scale: choose the best point on pilot runs, then test it.
    cfgs = with_usual_wait(cfgs)
    jobs = [(replace(c, selectivity=s), "selective") for c in cfgs for s in SCALE]
    pilot, test = run_all(jobs, TUNE_REPS, PILOT_SEED), run_all(jobs, REPS)
    n, rows = len(SCALE), []
    for i, label in enumerate(labels):
        tuned = int(np.argmin([costs(r).mean() for r in pilot[i * n:(i + 1) * n]]))
        tests = [costs(r) for r in test[i * n:(i + 1) * n]]
        wait, fixed = tests[-1], tests[SCALE.index(1)]
        loss, loss_ci = mean_ci(fixed - tests[tuned])
        rows.append(dict(label, best_selectivity="wait" if tuned == n - 1 else SCALE[tuned],
                         best_saves_musd=round((wait - tests[tuned]).mean(), 1),
                         fixed_rule_loses_musd=round(loss, 1), loses_ci95=round(loss_ci, 1),
                         **{f"saves_at_{s:g}": round((wait - t).mean(), 1)
                            for s, t in zip(SCALE[:-1], tests)}))
    write("selectivity_scale.csv", rows)


def false_alarm_or_busy_rig():
    """Split the harm of false alarms into wasted pumps and lost rig time."""
    rows = []
    for wells in (0, 1, 2):
        for f in (0.1, 0.2, 0.3):
            c = replace(base(), drill_wells_per_year=wells, false_alarms_per_year=f)
            none = replace(c, false_alarms_per_year=0)
            wait, clean, full, no_rig = run_all(
                [(c, "reactive"), (none, "alarm"), (c, "alarm"),
                 (replace(c, false_alarms_use_rig=False), "alarm")], REPS)
            free_pumps = costs(full) - np.array([r.false_preventive for r in full]) * c.workover_cost / 1e6
            row = {"new_wells_per_year": wells, "false_alarms_per_pump_year": f,
                   "rig_use_wait": round(np.mean([r.rig_utilization for r in wait]), 3),
                   "rig_use_act": round(np.mean([r.rig_utilization for r in full]), 3)}
            for tag, x in (("act_saves_no_false_alarms", costs(clean)), ("act_saves", costs(full)),
                           ("act_saves_if_false_alarms_need_no_rig", costs(no_rig)),
                           ("act_saves_if_wasted_pumps_were_free", free_pumps)):
                m, ci = mean_ci(costs(wait) - x)
                row[tag], row[tag + "_ci95"] = round(m, 1), round(ci, 1)
            rows.append(row)
    write("false_alarm_or_busy_rig.csv", rows)


def waiting_time():
    rows = []
    for prep in (0, 30, 60):
        for campaign in (1, 4):
            c = replace(base(), prep_days=prep, drill_campaign_wells=campaign)
            res = run_all([(c, "reactive")], REPS)[0]
            m, ci = mean_ci([r.mean_wait for r in res])
            rows.append({"planning_days": prep, "wells_per_campaign": campaign,
                         "wait_days": round(m, 1), "ci95": round(ci, 1),
                         "rig_use": round(np.mean([r.rig_utilization for r in res]), 3)})
    write("waiting_time.csv", rows)


def backup_pumps():
    rows, none = [], None
    for share in (1.0, 0.5):
        for wells in (0, 9, 47):
            if wells == 0 and share != 1.0:
                continue
            c = replace(base(), backup_wells=wells, backup_life_share=share)
            ideal = replace(c, recall=1, false_alarms_per_year=0)
            wait, act, best = run_all([(c, "reactive"), (c, "alarm"), (ideal, "alarm")], REPS)
            none = costs(wait) if none is None else none
            row = {"backup_wells": wells, "second_pump_life_share": share,
                   "rig_use_wait": round(np.mean([r.rig_utilization for r in wait]), 3)}
            for tag, x in (("backup_only", costs(wait)), ("backup_and_act", costs(act)),
                           ("backup_and_perfect_warnings", costs(best))):
                m, ci = mean_ci(none - x) if not np.allclose(none, x) else (0.0, 0.0)
                row[f"saves_{tag}"], row[f"{tag}_ci95"] = round(m, 1), round(ci, 1)
            m, ci = mean_ci(costs(wait) - costs(act))
            row["warnings_still_save"], row["still_ci95"] = round(m, 1), round(ci, 1)
            jobs = np.mean([r.backup_workovers for r in wait])
            row["break_even_extra_cost_musd_per_job"] = (
                round((none - costs(wait)).mean() / jobs, 1) if wells else "")
            rows.append(row)
    write("backup_pumps.csv", rows)


def sensitivity():
    b, x = base(), ClockInputs.from_yaml()
    varied = pump_lives(replace(x, wear_spread=1.0, insulation_spread=1.0), 5000)["life"]
    varied = tuple(float(v) for v in varied * b.life_mean / varied.mean())
    changes = {
        "base case": {},
        "failures caught 40%": {"recall": 0.4}, "failures caught 80%": {"recall": 0.8},
        "late new well costs half": {"new_well_rate": 1000},
        "late new well costs double": {"new_well_rate": 4000},
        "no cost for drilling delay": {"cost_drilling_delay": False},
        "planning takes 0 days": {"prep_days": 0}, "planning takes 60 days": {"prep_days": 60},
        "new wells drilled 4 at a time": {"drill_campaign_wells": 4},
        "1 new well a year": {"drill_wells_per_year": 1},
        "half of late oil is recovered": {"lost_oil_share": 0.5},
        "oil at USD 50": {"oil_price": 50}, "oil at USD 90": {"oil_price": 90},
        "pumps last 2.5 years": {"life": 2.5}, "pumps last 5 years": {"life": 5},
        "pumps differ more": {"life_table": varied},
        "workovers take twice as long": {"workover_days": (14, 30)},
    }
    cfgs, labels = [], []
    for f in (0.1, 0.2):
        for name, change in changes.items():
            change = dict(change)
            c = replace(b, false_alarms_per_year=f)
            if "life" in change:
                mean = change.pop("life") * 365
                c = replace(c, life_mean=mean,
                            life_table=tuple(v * mean / b.life_mean for v in b.life_table))
            cfgs.append(replace(c, **change))
            labels.append({"change": name, "false_alarms_per_pump_year": f})
    write("sensitivity.csv", three_rules(cfgs, labels))


def break_even():
    """False alarm rate at which acting on every warning stops paying:
    formula against simulation. The formula ignores the queue."""
    grid, rows = np.arange(0, 0.31, 0.025), []
    for kind in ("clocks", "random"):
        for wells in (0, 1, 2):
            c = replace(base(), drill_wells_per_year=wells)
            c = c if kind == "clocks" else at_random(c)
            c = with_usual_wait([c])[0]

            def gain(f):
                b, k = act_or_wait(replace(c, false_alarms_per_year=f), np.mean(c.oil_rate), 0)
                return b - k
            formula = brentq(gain, 1e-6, 50)
            res = run_all([(c, "reactive")] + [(replace(c, false_alarms_per_year=float(f)), "alarm")
                                               for f in grid], REPS)
            saves = np.array([(costs(res[0]) - costs(r)) for r in res[1:]])

            def crossing(y):
                i = np.flatnonzero(y < 0)
                if not len(i):
                    return np.nan
                i = i[0]
                return grid[i - 1] + y[i - 1] / (y[i - 1] - y[i]) * (grid[i] - grid[i - 1])

            rng = np.random.default_rng(0)
            boot = [crossing(saves[:, rng.integers(REPS, size=REPS)].mean(axis=1)) for _ in range(1000)]
            beyond = np.mean(np.isnan(boot)) > 0.025      # still pays at the end of the grid
            rows.append({"failures": kind, "new_wells_per_year": wells,
                         "usual_wait_days": round(c.expected_wait, 1),
                         "formula_false_alarms": round(formula, 3),
                         "simulated_false_alarms": f"about {grid[-1]:g} or more" if beyond
                         else round(crossing(saves.mean(axis=1)), 3),
                         "low95": "" if beyond else round(np.percentile(boot, 2.5), 3),
                         "high95": "" if beyond else round(np.percentile(boot, 97.5), 3)})
    write("break_even.csv", rows)


PARTS = (decision_map, false_alarm_or_busy_rig, waiting_time, backup_pumps, sensitivity, break_even)

if __name__ == "__main__":
    for part in PARTS:
        if len(sys.argv) == 1 or part.__name__ in sys.argv[1:]:
            part()
            print("done", part.__name__, flush=True)
