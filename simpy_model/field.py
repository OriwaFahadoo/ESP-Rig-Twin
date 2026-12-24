"""Discrete-event model of an offshore ESP field served by one rig.

All times are in days. The rig does one job at a time and never interrupts a
job. See docs/model.md for the rules and simplifications.
"""

from dataclasses import dataclass, field as dc_field
from math import gamma
from pathlib import Path

import numpy as np
import simpy
import yaml

YEAR = 365.0
POLICIES = ("reactive", "interval", "alarm", "opportunistic")


@dataclass(frozen=True)
class FieldConfig:
    platforms: int = 6
    wells: int = 50
    oil_rate: tuple = (1000, 3000)      # bbl/day per well, uniform
    life_mean: float = 1277.5           # pump run life
    life_shape: float = 1.5             # Weibull shape
    move_days: tuple = (2, 5)
    workover_days: tuple = (7, 15)
    drill_days: tuple = (40, 60)
    drill_wells_per_year: float = 2
    oil_price: float = 70
    workover_cost: float = 4e6
    interval_days: float = 1095         # replacement age, "interval" policy
    alarm_horizon: float = 60
    recall: float = 0.8                 # share of failures that get an alarm
    false_alarms_per_year: float = 0.1  # per pump
    horizon: float = 10 * YEAR
    warmup: float = 1 * YEAR

    @classmethod
    def from_yaml(cls, path=None, **overrides):
        path = path or Path(__file__).parents[1] / "params" / "field.yaml"
        p = yaml.safe_load(Path(path).read_text())
        values = dict(
            platforms=p["field"]["platforms"]["value"],
            wells=p["field"]["esp_wells"]["value"],
            oil_rate=tuple(p["field"]["oil_rate_bbl_per_day"]["range"]),
            life_mean=p["pump"]["mean_run_life_days"]["value"],
            life_shape=p["pump"]["weibull_shape"]["value"],
            move_days=tuple(p["rig"]["move_days"]["range"]),
            workover_days=tuple(p["workover"]["duration_days"]["range"]),
            workover_cost=float(np.mean(p["workover"]["cost_usd"]["range"])),
            drill_days=tuple(p["drilling"]["days_per_well"]["range"]),
            drill_wells_per_year=p["drilling"]["wells_per_year"]["value"],
            oil_price=p["economics"]["oil_price_usd_per_bbl"]["value"],
            interval_days=p["policy"]["replacement_age_days"]["value"],
            alarm_horizon=p["prediction"]["alarm_horizon_days"]["value"],
            recall=p["prediction"]["recall"]["value"],
            false_alarms_per_year=p["prediction"]["false_alarms_per_pump_year"]["value"],
            horizon=p["simulation"]["horizon_years"]["value"] * YEAR,
            warmup=p["simulation"]["warmup_years"]["value"] * YEAR,
        )
        values.update(overrides)
        return cls(**values)


@dataclass
class Result:
    deferred_bbl: float = 0.0
    failures: int = 0
    repairs: int = 0            # workovers on failed wells
    preventive: int = 0         # workovers on wells still producing
    waits: list = dc_field(default_factory=list)   # failure to workover start
    rig_busy_days: float = 0.0
    drill_waits: list = dc_field(default_factory=list)
    rig_utilization: float = 0.0
    cost_usd: float = 0.0       # deferred revenue + workovers

    @property
    def mean_wait(self):
        return float(np.mean(self.waits)) if self.waits else 0.0


class _Well:
    def __init__(self, index, platform, rate):
        self.index, self.platform, self.rate = index, platform, rate
        self.pump = 0            # sequence number of the installed pump
        self.failed_at = None
        self.flagged_at = None   # when a preventive job was requested
        self.down_from = None    # set while a workover is under way


class _Field:
    def __init__(self, cfg, policy, seed, rep):
        if policy not in POLICIES:
            raise ValueError(f"policy must be one of {POLICIES}")
        self.cfg, self.policy, self.key = cfg, policy, (seed, rep)
        self.env, self.res = simpy.Environment(), Result()
        rng = np.random.default_rng((*self.key, 0))
        rates = rng.uniform(*cfg.oil_rate, cfg.wells)
        self.wells = [_Well(i, i % cfg.platforms, r) for i, r in enumerate(rates)]
        self.rig_rng = np.random.default_rng((*self.key, 1))
        self.drill_queue, self.rig_platform = [], 0
        self.job_start = None
        self.wake = self.env.event()
        for well in self.wells:
            self.install(well, first=True)
        if cfg.drill_wells_per_year > 0:
            self.env.process(self.drilling_program())
        self.env.process(self.rig())

    # --- pumps -----------------------------------------------------------
    def install(self, well, first=False):
        """Install a pump. Its random draws depend only on the well and pump
        number, so every policy faces the same pumps."""
        cfg = self.cfg
        rng = np.random.default_rng((*self.key, 2, well.index, well.pump))
        scale = cfg.life_mean / gamma(1 + 1 / cfg.life_shape)
        # The first pumps are already part-used, so failures are spread out.
        age = rng.uniform(0, cfg.life_mean) if first else 0.0
        life = scale * rng.weibull(cfg.life_shape)
        while life <= age:
            life = scale * rng.weibull(cfg.life_shape)
        detected = rng.random() < cfg.recall
        gap = rng.exponential()
        well.failed_at = well.flagged_at = None
        self.env.process(self.fail_later(well, well.pump, life - age))

        flag = None
        if self.policy == "interval":
            flag = max(cfg.interval_days - age, 0)
        elif self.policy in ("alarm", "opportunistic"):
            times = []
            if detected:
                times.append(max(life - age - cfg.alarm_horizon, 0))
            if cfg.false_alarms_per_year > 0:
                times.append(gap * YEAR / cfg.false_alarms_per_year)
            flag = min(times, default=None)
        if flag is not None:
            self.env.process(self.flag_later(well, well.pump, flag))

    def fail_later(self, well, pump, delay):
        yield self.env.timeout(delay)
        if well.pump == pump:
            well.failed_at = self.env.now
            if self.env.now >= self.cfg.warmup:
                self.res.failures += 1
            self.notify()

    def flag_later(self, well, pump, delay):
        yield self.env.timeout(delay)
        if well.pump == pump and well.failed_at is None:
            well.flagged_at = self.env.now
            self.notify()

    # --- rig -------------------------------------------------------------
    def drilling_program(self):
        rng = np.random.default_rng((*self.key, 3))
        while True:
            yield self.env.timeout(YEAR / self.cfg.drill_wells_per_year)
            self.drill_queue.append((self.env.now, int(rng.integers(self.cfg.platforms)),
                                     rng.uniform(*self.cfg.drill_days)))
            self.notify()

    def notify(self):
        if not self.wake.triggered:
            self.wake.succeed()

    def next_well(self):
        failed = [w for w in self.wells if w.failed_at is not None]
        flagged = [w for w in self.wells if w.failed_at is None and w.flagged_at is not None]
        if self.policy == "opportunistic":
            here = [w for w in failed + flagged if w.platform == self.rig_platform]
            if here:
                return min(here, key=lambda w: (w.failed_at is None, w.failed_at or w.flagged_at))
        if failed:
            return min(failed, key=lambda w: w.failed_at)
        if flagged:
            return min(flagged, key=lambda w: w.flagged_at)
        return None

    def rig(self):
        env = self.env
        while True:
            well = self.next_well()
            if well is None and not self.drill_queue:
                self.wake = env.event()
                yield self.wake
                continue
            start = self.job_start = env.now
            if well is not None:
                yield from self.move(well.platform)
                yield from self.workover(well)
            else:
                due, platform, days = self.drill_queue.pop(0)
                if env.now >= self.cfg.warmup:
                    self.res.drill_waits.append(env.now - due)
                yield from self.move(platform)
                yield env.timeout(days)
            self.res.rig_busy_days += self.measured(start, env.now)
            self.job_start = None

    def move(self, platform):
        if platform != self.rig_platform:
            yield self.env.timeout(self.rig_rng.uniform(*self.cfg.move_days))
            self.rig_platform = platform

    def workover(self, well):
        env = self.env
        was_failed, down_from = well.failed_at is not None, env.now
        if was_failed:
            down_from = well.failed_at
        if env.now >= self.cfg.warmup:
            if was_failed:
                self.res.repairs += 1
                self.res.waits.append(env.now - well.failed_at)
            else:
                self.res.preventive += 1
        well.pump += 1           # the old pump can no longer fail or be flagged
        well.failed_at, well.flagged_at = None, None
        well.down_from = down_from
        rng = np.random.default_rng((*self.key, 4, well.index, well.pump))
        yield env.timeout(rng.uniform(*self.cfg.workover_days))
        self.res.deferred_bbl += self.measured(down_from, env.now) * well.rate
        well.down_from = None
        self.install(well)

    def measured(self, start, end):
        """Days of [start, end] that fall inside the measured period."""
        return max(0.0, min(end, self.cfg.horizon) - max(start, self.cfg.warmup))

    def run(self):
        cfg, res = self.cfg, self.res
        self.env.run(until=cfg.horizon)
        if self.job_start is not None:   # job still running at the end
            res.rig_busy_days += self.measured(self.job_start, cfg.horizon)
        for w in self.wells:     # wells still shut at the end
            down = w.failed_at if w.failed_at is not None else w.down_from
            if down is not None:
                res.deferred_bbl += self.measured(down, cfg.horizon) * w.rate
        res.rig_utilization = res.rig_busy_days / (cfg.horizon - cfg.warmup)
        res.cost_usd = (res.deferred_bbl * cfg.oil_price
                        + (res.repairs + res.preventive) * cfg.workover_cost)
        return res


def simulate(cfg=None, policy="reactive", seed=2027, rep=0):
    """Run one replication and return a Result."""
    return _Field(cfg or FieldConfig.from_yaml(), policy, seed, rep).run()
