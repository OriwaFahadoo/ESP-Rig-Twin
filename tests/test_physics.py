import pytest

from physics import motor
from physics.well import friction, head, operating_flow, Well, G


def test_operating_point_balances_pressure():
    w = Well()
    q = operating_flow(60, w)
    supplied = w.reservoir_pressure - q / w.productivity + w.density * G * head(q, 60, w)
    needed = w.wellhead_pressure + w.density * G * w.depth + friction(q, w)
    assert supplied == pytest.approx(needed)


def test_affinity_laws():
    assert head(0.012 * 0.5, 30) == pytest.approx(head(0.012, 60) * 0.25)


def test_wear_and_lower_speed_reduce_flow():
    assert operating_flow(60, wear=0.2) < operating_flow(60)
    assert operating_flow(45) < operating_flow(60)


def test_motor_current_matches_nameplate():
    """900 hp should draw close to the published 124 A."""
    m = motor.Motor()
    state = motor.solve(motor.slip_for_power(900 * 745.7, m), m)
    assert state["amps"] == pytest.approx(m.amps, rel=0.05)


def test_motor_rejects_overload():
    with pytest.raises(ValueError):
        motor.slip_for_power(10e6)


def test_hot_cable_drops_more_voltage():
    assert motor.cable_drop(120, 0.8, temp_c=100) > motor.cable_drop(120, 0.8, temp_c=20)
