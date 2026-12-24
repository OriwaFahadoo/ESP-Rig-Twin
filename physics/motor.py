"""Steady-state induction motor and cable (per-phase equivalent circuit).

Default motor and cable: Table II of Lingom et al.,
https://www.osti.gov/servlets/purl/1847523 (900 hp, 4385 V, 124 A, 60 Hz).
Core loss is neglected. Derivation: docs/physics/esp_physics.pdf, sections 4-5.
"""

from dataclasses import dataclass
from math import pi, sqrt

from scipy.optimize import brentq


@dataclass(frozen=True)
class Motor:
    volts: float = 4385.0        # line to line
    amps: float = 124.0
    hz: float = 60.0
    pole_pairs: int = 2
    rs_pu: float = 0.034
    xs_pu: float = 0.0851
    rr_pu: float = 0.043
    lr_h: float = 5.2e-3
    xm_pu: float = 1.92

    @property
    def z_base(self):
        return self.volts / sqrt(3) / self.amps


def solve(slip, motor=Motor(), hz=None):
    """Motor state at a given slip, with constant volts per hertz."""
    hz = hz or motor.hz
    k, z = hz / motor.hz, motor.z_base
    v = motor.volts / sqrt(3) * k
    zs = complex(motor.rs_pu * z, motor.xs_pu * z * k)
    zm = 1j * motor.xm_pu * z * k
    zr = complex(motor.rr_pu * z / slip, 2 * pi * hz * motor.lr_h)
    i_s = v / (zs + zm * zr / (zm + zr))
    i_r = i_s * zm / (zm + zr)
    w_sync = 2 * pi * hz / motor.pole_pairs
    gap = 3 * abs(i_r) ** 2 * zr.real
    p_in = 3 * (v * i_s.conjugate()).real
    p_out = gap * (1 - slip)
    return {"amps": abs(i_s), "torque": gap / w_sync, "p_in": p_in, "p_out": p_out,
            "efficiency": p_out / p_in, "power_factor": p_in / (3 * v * abs(i_s)),
            "rpm": w_sync * (1 - slip) * 30 / pi, "loss": p_in - p_out}


def slip_for_power(p_out, motor=Motor(), hz=None):
    """Slip on the stable side of the torque curve that delivers p_out [W]."""
    slips = [i / 1000 for i in range(1, 400)]
    peak = max(slips, key=lambda s: solve(s, motor, hz)["p_out"])
    if solve(peak, motor, hz)["p_out"] < p_out:
        raise ValueError("load is above the motor's maximum power")
    return brentq(lambda s: solve(s, motor, hz)["p_out"] - p_out, 1e-6, peak)


def cable_drop(amps, power_factor, km=1.5, ohm_per_km=0.160, mh_per_km=0.34, hz=60.0, temp_c=20.0):
    """Approximate line-to-line voltage drop along the cable, in volts.
    Resistance is corrected for copper from 20 C."""
    r = ohm_per_km * km * (234.5 + temp_c) / (234.5 + 20)
    x = 2 * pi * hz * mh_per_km * 1e-3 * km
    return sqrt(3) * amps * (r * power_factor + x * sqrt(1 - power_factor**2))
