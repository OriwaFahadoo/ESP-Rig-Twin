from dataclasses import replace

import numpy as np
import pytest

from physics.clocks import ClockInputs, field_motor, field_well, pump_lives, wear_curves, weibull_shape
from physics import motor
from physics.well import BBL_PER_DAY, operating_flow

X = ClockInputs.from_yaml()


def test_clocks_match_the_two_fitted_targets():
    p = pump_lives(X, 5000)
    assert p["life"].mean() == pytest.approx(X.mean_life, rel=1e-3)
    assert p["electrical"].mean() == pytest.approx(X.electrical_share, abs=1e-3)


@pytest.mark.parametrize("share", [0.02, 0.98])
def test_one_clock_can_dominate(share):
    p = pump_lives(replace(X, electrical_share=share), 5000)
    assert p["electrical"].mean() == pytest.approx(share, abs=1e-3)
    assert p["life"].mean() == pytest.approx(X.mean_life, rel=1e-3)


def test_well_and_motor_fit_the_field_model():
    """About 1,000-3,000 bbl/d of oil at 50% water, and a two-pole motor with room to spare."""
    assert 2000 < operating_flow(60, field_well()) / BBL_PER_DAY < 6000
    m = field_motor(X.motor_kw)
    s = motor.solve(motor.slip_for_power(X.motor_kw * 1e3, m), m)
    assert 3300 < s["rpm"] < 3600
    assert s["amps"] == pytest.approx(m.amps, rel=0.05)
    assert wear_curves(X)["shaft_kw"].max() < X.motor_kw


def test_wear_lowers_flow_and_pressure():
    c = wear_curves(X)
    assert np.all(np.diff(c["flow_bbl"]) < 0) and np.all(np.diff(c["pressure_psi"]) < 0)


def test_warning_never_exceeds_life():
    p = pump_lives(X, 2000)
    assert np.all((p["warning"] >= 0) & (p["warning"] <= p["life"] + 1e-9))


def test_weibull_fit_recovers_a_known_shape():
    x = np.random.default_rng(1).weibull(1.8, 20000)
    assert weibull_shape(x) == pytest.approx(1.8, rel=0.03)
