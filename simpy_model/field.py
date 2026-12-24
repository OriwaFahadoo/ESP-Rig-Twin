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
POLICIES = ("reactive", "interval", "alarm", "opportunistic", "selective")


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
    prep_days: float = 0                # planning and parts, before a pump job can start
    drill_campaign_wells: int = 1       # wells drilled back to back in one rig visit
    new_well_rate: float = 2000         # bbl/day a late new well would have produced
    cost_drilling_delay: bool = True
    lost_oil_share: float = 1.0         # share of late oil that is counted as lost
    backup_wells: int = 0               # wells with a second pump, highest rates first
    backup_life_share: float = 1.0      # life of the second pump, as a share of a new one
    backup_extra_cost: float = 0.0      # extra cost of each workover on such a well
    false_alarms_use_rig: bool = True   # False only to separate the effects of false alarms
    drilling_first: bool = False        # waiting new wells go ahead of warned wells
    warning_spread: float = 0.0         # a true warning comes H x (1 +/- this) before failure
    warning_expiry: float = 0.0         # drop a warning after this many H; 0 = never
    selectivity: float = 1.0            # selective rule: act if benefit > selectivity x cost
    expected_wait: float = 45           # selective rule: usual wait for the rig, days
    life_table: tuple = ()              # pump lives from physics/clocks.py; empty = Weibull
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
            drilling_first=p["policy"]["drilling_first"]["value"],
            warning_spread=p["prediction"]["warning_spread"]["value"],
            warning_expiry=p["prediction"]["warning_expiry"]["value"],
            recall=p["prediction"]["recall"]["value"],
            false_alarms_per_year=p["prediction"]["false_alarms_per_pump_year"]["value"],
            prep_days=p["workover"]["prep_days"]["value"],
            drill_campaign_wells=p["drilling"]["campaign_wells"]["value"],
            new_well_rate=p["drilling"]["new_well_rate_bbl_per_day"]["value"],
            lost_oil_share=p["economics"]["lost_oil_share"]["value"],
            backup_extra_cost=float(p["backup_pump"]["extra_cost_usd"]["value"]),
            horizon=p["simulation"]["horizon_years"]["value"] * YEAR,
            warmup=p["simulation"]["warmup_years"]["value"] * YEAR,
        )
        values.update(overrides)
        return cls(**values)


def share_of_warnings_right(cfg):
    """Chance that a warning is right, from the average failure rate."""
    caught = cfg.recall * YEAR / cfg.life_mean         # per pump-year
    total = caught + cfg.false_alarms_per_year
    return caught / total if total > 0 else 0.0


def act_or_wait(cfg, rate, new_wells_waiting):
    """Expected benefit and cost [USD] of acting on one warning now.

    Uses only what an operator would know. If the warning is right, the well
    avoids the usual wait for the rig, but no more than the warning time, and
    gives up a little pump life. If it is wrong, a working pump is replaced,
    the well is shut for the job, and new wells wait for the rig.
    """
    p = share_of_warnings_right(cfg)
    oil = cfg.oil_price * cfg.lost_oil_share
    job = sum(cfg.workover_days) / 2
    visit = job + sum(cfg.move_days) / 2
    benefit = p * min(cfg.expected_wait, cfg.alarm_horizon) * rate * oil
    wasted = (cfg.workover_cost + job * rate * oil
              + visit * new_wells_waiting * cfg.new_well_rate * oil)
    life_given_up = cfg.workover_cost * min(cfg.alarm_horizon / cfg.life_mean, 1)
    return benefit, (1 - p) * wasted + p * life_given_up


@dataclass
class Result:
    deferred_bbl: float = 0.0
    failures: int = 0
    repairs: int = 0            # workovers on failed wells
    preventive: int = 0         # workovers on wells still producing
    waits: list = dc_field(default_factory=list)   # failure to workover start
    false_preventive: int = 0   # of which, pumps that were not about to fail
    cancelled_plans: int = 0    # requests dropped because the warning ran out
    backup_workovers: int = 0   # workovers on wells with a backup pump
    late_well_days: float = 0.0 # days that new wells started late, summed over wells
    deferred_cost: float = 0.0
    drilling_cost: float = 0.0
    workover_cost: float = 0.0
    rig_busy_days: float = 0.0
    drill_waits: list = dc_field(default_factory=list)
    rig_utilization: float = 0.0
    cost_usd: float = 0.0       # late oil + late new wells + workovers

    @property
    def mean_wait(self):
        return float(np.mean(self.waits)) if self.waits else 0.0


class _Well:
    def __init__(self, index, platform, rate):
        self.index, self.platform, self.rate = index, platform, rate
        self.pump = 0            # sequence number of the installed pump
        self.failed_at = None
        self.flagged_at = None   # when a preventive job was requested
        self.accepted_at = None  # when the rule decided to act on the warning
        self.fails_at = None     # hidden from the rules, used only for counting
        self.detected = False
        self.lead = 0.0          # days between the true warning and failure
        self.last_warning = None
        self.backup = False      # has a second pump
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
        for well in sorted(self.wells, key=lambda w: -w.rate)[:cfg.backup_wells]:
            well.backup = True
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
        # The first pumps are already part-used, so failures are spread out.
        age = rng.uniform(0, cfg.life_mean) if first else 0.0
        life = self.draw_life(rng)
        while life <= age:
            life = self.draw_life(rng)
        detected = rng.random() < cfg.recall
        gap, switch = rng.exponential(), 0.0
        if well.backup:
            # The second pump takes over when the first fails, so the rig is
            # needed only after both. Warnings count only for the second pump.
            switch = max(life - age, 0)
            life += self.draw_life(rng) * cfg.backup_life_share
        well.failed_at = well.flagged_at = well.accepted_at = None
        well.fails_at, well.detected = self.env.now + life - age, detected
        well.last_warning = None
        extra = np.random.default_rng((*self.key, 5, well.index, well.pump))
        well.lead = cfg.alarm_horizon * extra.uniform(1 - cfg.warning_spread, 1 + cfg.warning_spread)
        self.env.process(self.fail_later(well, well.pump, life - age))

        flag = None
        if self.policy == "interval":
            flag = max(cfg.interval_days - age, 0)
        elif self.policy == "reactive":
            pass
        elif cfg.warning_expiry > 0:
            if detected:
                self.env.process(self.warn_later(well, well.pump, max(life - age - well.lead, switch)))
            if cfg.false_alarms_per_year > 0:
                self.env.process(self.false_alarms(well, well.pump, switch, gap, extra))
        else:                    # a warning never runs out, so only the first one counts
            times = []
            if detected:
                times.append(max(life - age - well.lead, switch))
            if cfg.false_alarms_per_year > 0:
                times.append(switch + gap * YEAR / cfg.false_alarms_per_year)
            flag = min(times, default=None)
        if flag is not None:
            self.env.process(self.flag_later(well, well.pump, flag))

    def draw_life(self, rng):
        cfg = self.cfg
        if cfg.life_table:
            return cfg.life_table[rng.integers(len(cfg.life_table))]
        return cfg.life_mean / gamma(1 + 1 / cfg.life_shape) * rng.weibull(cfg.life_shape)

    def fail_later(self, well, pump, delay):
        yield self.env.timeout(delay)
        if well.pump == pump:
            well.failed_at = self.env.now
            if self.env.now >= self.cfg.warmup:
                self.res.failures += 1
            self.notify_when_ready(well)

    def flag_later(self, well, pump, delay):
        yield self.env.timeout(delay)
        if well.pump == pump and well.failed_at is None:
            well.flagged_at = self.env.now
            if self.policy != "selective" or self.worth_acting(well):
                self.accept(well)

    def false_alarms(self, well, pump, start, gap, rng):
        delay = start + gap * YEAR / self.cfg.false_alarms_per_year
        while well.pump == pump and well.failed_at is None:
            yield from self.warn_later(well, pump, delay)
            delay = rng.exponential() * YEAR / self.cfg.false_alarms_per_year

    def warn_later(self, well, pump, delay):
        """A warning that runs out. A second one while the first is open extends it."""
        yield self.env.timeout(delay)
        if well.pump != pump or well.failed_at is not None:
            return
        well.last_warning = self.env.now
        self.env.process(self.expire_later(well, pump, self.env.now))
        if well.flagged_at is None:
            yield from self.flag_later(well, pump, 0)

    def expire_later(self, well, pump, warned_at):
        # a millionth of a day later, so that a pump failing on the last day still counts
        yield self.env.timeout(self.cfg.warning_expiry * self.cfg.alarm_horizon + 1e-6)
        if well.pump == pump and well.failed_at is None and well.last_warning == warned_at:
            if well.accepted_at is not None and self.env.now >= self.cfg.warmup:
                self.res.cancelled_plans += 1
            well.flagged_at = well.accepted_at = None

    def accept(self, well):
        """Put a warned well on the rig's list. Planning starts now."""
        well.accepted_at = self.env.now
        if not self.cfg.false_alarms_use_rig and self.is_false(well):
            self.env.process(self.without_rig(well, well.pump))
        else:
            self.notify_when_ready(well)

    def is_false(self, well):
        """Would this pump have kept running past the warning time?"""
        early = well.fails_at - self.env.now > well.lead + 1e-6
        return early or not well.detected

    def worth_acting(self, well):
        benefit, cost = act_or_wait(self.cfg, well.rate, len(self.drill_queue)
                                    * self.cfg.drill_campaign_wells)
        return benefit > self.cfg.selectivity * cost

    def ready_at(self, well):
        start = well.accepted_at if well.accepted_at is not None else well.failed_at
        return start + self.cfg.prep_days

    def ready(self, well):
        return self.ready_at(well) <= self.env.now + 1e-9

    def notify_when_ready(self, well):
        if self.ready(well):
            self.notify()
        else:
            self.env.process(self.notify_at(self.ready_at(well)))

    def notify_at(self, time):
        yield self.env.timeout(time - self.env.now)
        self.notify()

    def without_rig(self, well, pump):
        """Replace a wrongly flagged pump without using the rig (test case only)."""
        yield self.env.timeout(self.cfg.prep_days)
        if well.pump == pump:
            yield from self.workover(well)

    # --- rig -------------------------------------------------------------
    def drilling_program(self):
        rng = np.random.default_rng((*self.key, 3))
        while True:
            yield self.env.timeout(YEAR * self.cfg.drill_campaign_wells
                                   / self.cfg.drill_wells_per_year)
            self.drill_queue.append((self.env.now, int(rng.integers(self.cfg.platforms)),
                                     sum(rng.uniform(*self.cfg.drill_days)
                                         for _ in range(self.cfg.drill_campaign_wells))))
            self.notify()

    def notify(self):
        if not self.wake.triggered:
            self.wake.succeed()

    def next_well(self):
        if self.policy == "selective":     # the drilling queue may have changed
            for w in self.wells:
                if (w.failed_at is None and w.flagged_at is not None
                        and w.accepted_at is None and self.worth_acting(w)):
                    self.accept(w)
        failed = [w for w in self.wells if w.failed_at is not None and self.ready(w)]
        flagged = [w for w in self.wells
                   if w.failed_at is None and w.accepted_at is not None and self.ready(w)
                   and (self.cfg.false_alarms_use_rig or not self.is_false(w))]
        if self.policy == "opportunistic":
            here = [w for w in failed + flagged if w.platform == self.rig_platform]
            if here:
                return min(here, key=lambda w: (w.failed_at is None, w.failed_at or w.flagged_at))
        if failed:
            return min(failed, key=lambda w: w.failed_at)
        if flagged and not (self.cfg.drilling_first and self.drill_queue):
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
                self.add_late_well(due, env.now)
                yield from self.move(platform)
                yield env.timeout(days)
            self.res.rig_busy_days += self.measured(start, env.now)
            self.job_start = None

    def add_late_well(self, due, start):
        self.res.late_well_days += self.measured(due, start) * self.cfg.drill_campaign_wells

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
                self.res.false_preventive += self.is_false(well)
            self.res.backup_workovers += well.backup
        well.pump += 1           # the old pump can no longer fail or be flagged
        well.failed_at = well.flagged_at = well.accepted_at = None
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
        for due, _, _ in self.drill_queue:      # new wells still waiting at the end
            self.add_late_well(due, cfg.horizon)
        res.rig_utilization = res.rig_busy_days / (cfg.horizon - cfg.warmup)
        oil = cfg.oil_price * cfg.lost_oil_share
        res.deferred_cost = res.deferred_bbl * oil
        res.drilling_cost = (res.late_well_days * cfg.new_well_rate * oil
                             if cfg.cost_drilling_delay else 0.0)
        res.workover_cost = ((res.repairs + res.preventive) * cfg.workover_cost
                             + res.backup_workovers * cfg.backup_extra_cost)
        res.cost_usd = res.deferred_cost + res.drilling_cost + res.workover_cost
        return res


def simulate(cfg=None, policy="reactive", seed=2027, rep=0):
    """Run one replication and return a Result."""
    return _Field(cfg or FieldConfig.from_yaml(), policy, seed, rep).run()
