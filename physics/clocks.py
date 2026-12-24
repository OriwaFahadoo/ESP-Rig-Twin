"""Two failure clocks: motor insulation (electrical) and pump wear (mechanical).

A pump fails when the first of its two clocks runs out. Run from the
repository root to write the table that the rig model reads:

    python -m physics.clocks

Mechanical: head loss w grows in a straight line, w = k t, and k differs
between pumps. The pump has failed when w reaches a limit.
Electrical: insulation life halves for every 10 C hotter, and damage adds up
until the insulation fails. A worn pump moves less fluid, which cools the
motor less, so wear also speeds up the electrical clock.

Only two numbers are fitted, the typical speed of each clock, so that the
average life and the share of electrical failures match params/field.yaml.
Equations and assumptions: docs/failure_clocks.md.
"""

import csv
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import yaml
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

from physics import motor
from physics.well import BBL_PER_DAY, G, Well, head, operating_flow

ROOT = Path(__file__).parents[1]
TABLE = ROOT / "params" / "pump_lives.csv"
PSI = 6894.76
YEAR = 365.0
SEED = 2027


def field_well(size=0.443):
    """The published well and pump, scaled so that it makes about 4,000 bbl/d
    of liquid. Head is unchanged and flow is multiplied by `size`."""
    w = Well()
    c0, c1, c2 = w.curve
    return replace(w, productivity=w.productivity * size, pipe_area=w.pipe_area * size,
                   pipe_diameter=w.pipe_diameter * size**0.5,
                   curve=(c0, c1 / size, c2 / size**2))


def field_motor(kw, volts=2000.0):
    """Two-pole motor with the per-unit circuit of the published 900 hp motor."""
    m = motor.Motor()
    amps = m.amps * (kw / (900 * 0.7457)) * m.volts / volts
    z_ratio = (volts / amps) / (m.volts / m.amps)
    return replace(m, volts=volts, amps=amps, pole_pairs=1, lr_h=m.lr_h * z_ratio)


@dataclass(frozen=True)
class ClockInputs:
    mean_life: float
    electrical_share: float
    wear_limit: float
    wear_spread: float
    insulation_spread: float
    fluid_temp_sd: float
    winding_rise: float
    degrees_per_halving: float
    motor_kw: float
    pump_efficiency: float

    @classmethod
    def from_yaml(cls):
        p = yaml.safe_load((ROOT / "params" / "field.yaml").read_text())
        c = {k: v["value"] for k, v in p["failure_clocks"].items()}
        return cls(mean_life=p["pump"]["mean_run_life_days"]["value"], **c)


def wear_curves(x, n=81):
    """Winding temperature rise and pressure across the pump as wear grows."""
    well, m = field_well(), field_motor(x.motor_kw)
    w = np.linspace(0, x.wear_limit, n)
    q = np.array([operating_flow(60, well, wear=v) for v in w])
    if q.min() <= 0:
        raise ValueError("the worn pump can no longer lift the fluid")
    # Lost head turns into heat, so shaft power follows the new pump's curve.
    shaft = np.array([well.density * G * head(v, 60, well) * v for v in q]) / x.pump_efficiency
    loss = np.array([motor.solve(motor.slip_for_power(p, m), m)["loss"] for p in shaft])
    rise = x.winding_rise * (loss / loss[0]) * (q[0] / q) ** 0.8
    pressure = np.array([well.density * G * head(a, 60, well, b) for a, b in zip(q, w)])
    return {"wear": w, "flow_bbl": q / BBL_PER_DAY, "shaft_kw": shaft / 1e3,
            "loss_kw": loss / 1e3, "rise": rise, "pressure_psi": pressure / PSI}


def pump_lives(x=None, n=20000, seed=SEED):
    """Draw n pumps. Returns a dict of arrays: life, electrical, warning."""
    x = x or ClockInputs.from_yaml()
    c = wear_curves(x)
    rng = np.random.default_rng(seed)
    z_wear, z_ins, z_temp = rng.standard_normal((3, n))
    speed = 2 ** ((c["rise"] - c["rise"][0]) / x.degrees_per_halving)
    # damage(w) = integral of ageing speed over wear, for a pump with k = 1
    steps = np.diff(c["wear"]) * (speed[1:] + speed[:-1]) / 2
    damage = np.concatenate([[0], np.cumsum(steps)])
    wear_at = PchipInterpolator(damage, c["wear"])

    def lives(log_wear, log_ins):
        k = np.exp(-log_wear + x.wear_spread * z_wear)          # wear per day
        hotter = 2 ** (x.fluid_temp_sd * z_temp / x.degrees_per_halving)
        budget = np.exp(log_ins + x.insulation_spread * z_ins) / hotter    # days when unworn
        mech = x.wear_limit / k
        need = budget * k
        elec = np.where(need < damage[-1], wear_at(np.minimum(need, damage[-1])) / k, np.inf)
        return k, mech, elec

    def share(log_wear, log_ins):
        _, m, e = lives(log_wear, log_ins)
        return (e < m).mean()

    def ins_for(log_wear):
        return brentq(lambda v: share(log_wear, v) - x.electrical_share, 0, 20, xtol=1e-6)

    def mean_gap(log_wear):
        _, m, e = lives(log_wear, ins_for(log_wear))
        return np.minimum(m, e).mean() - x.mean_life

    log_wear = brentq(mean_gap, 5, 14, xtol=1e-6)
    k, mech, elec = lives(log_wear, ins_for(log_wear))
    life = np.minimum(mech, elec)
    electrical = elec < mech
    return {"life": life, "electrical": electrical,
            "warning": warning_days(c, k, life, electrical)}


def warning_days(c, k, life, electrical):
    """Longest warning a gauge could give: from the day the sign is larger
    than the gauge error until failure. Zero if the sign never shows.

    Wear: drop in pressure across the pump, against 5 psi accuracy plus 15 psi
    a year of drift on each of two gauges. Insulation: rise in winding
    temperature, against 4 C. (SLB Phoenix xt150 datasheet.)
    """
    out = np.zeros(len(life))
    drop = c["pressure_psi"][0] - c["pressure_psi"]
    for i in range(len(life)):
        t = np.linspace(0, life[i], 400)
        w = k[i] * t
        if electrical[i]:
            seen = np.interp(w, c["wear"], c["rise"]) - c["rise"][0] > 4.0
        else:
            seen = np.interp(w, c["wear"], drop) > 2 * (5 + 15 * t / YEAR)
        # last day on which the sign was still hidden
        hidden = np.flatnonzero(~seen)
        last = hidden[-1] if len(hidden) else 0
        out[i] = life[i] - t[last] if last < len(t) - 1 else 0.0
    return out


def weibull_shape(life):
    """Maximum-likelihood Weibull shape, to compare with published fits."""
    log = np.log(life)
    return brentq(lambda b: (life**b * log).sum() / (life**b).sum() - 1 / b - log.mean(), 0.1, 20)


def read_lives(path=TABLE):
    with open(path) as f:
        return tuple(float(r["life_days"]) for r in csv.DictReader(f))


def main(rows=5000):
    p = pump_lives()
    with open(TABLE, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["life_days", "fail_mode", "warning_days"])
        for a, b, c in list(zip(p["life"], p["electrical"], p["warning"]))[:rows]:
            w.writerow([f"{a:.1f}", "electrical" if b else "mechanical", f"{c:.1f}"])
    print(f"mean life {p['life'].mean():.0f} days, electrical {p['electrical'].mean():.0%}, "
          f"Weibull shape {weibull_shape(p['life']):.2f}")


if __name__ == "__main__":
    main()
