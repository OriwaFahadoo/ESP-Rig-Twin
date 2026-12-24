"""Steady-state operating point of a well with an ESP.

Uses the published well and pump model listed in Appendix B of
arXiv:2409.19140 (based on Statoil's ESP model). The viscosity correction
factors are left at 1, so results are for a low-viscosity fluid.
SI units throughout. Derivation: docs/physics/esp_physics.pdf, sections 2-3.
"""

from dataclasses import dataclass

from scipy.optimize import brentq

G = 9.81
BBL_PER_DAY = 0.158987 / 86400     # m3/s


@dataclass(frozen=True)
class Well:
    reservoir_pressure: float = 1.26e7       # Pa
    productivity: float = 2.32e-9            # m3/s/Pa
    wellhead_pressure: float = 2.0e6         # Pa, assumed
    density: float = 950.0                   # kg/m3
    viscosity: float = 0.025                 # Pa s
    depth: float = 1000.0                    # m, vertical
    pipe_diameter: float = 0.1016            # m
    pipe_area: float = 0.008107              # m2
    pipe_lengths: tuple = (500.0, 1200.0)    # m, below and above the pump
    curve: tuple = (959.7, 7495.9, -1.2454e6)   # head [m] at base_hz, q in m3/s
    base_hz: float = 60.0


def head(q, hz, well=Well(), wear=0.0):
    """Pump head in metres. `wear` is the fraction of head lost."""
    ratio = hz / well.base_hz
    c0, c1, c2 = well.curve
    x = q / ratio
    return (1 - wear) * ratio**2 * (c0 + c1 * x + c2 * x**2)


def friction(q, well=Well()):
    """Friction pressure loss in Pa (Blasius, smooth pipe)."""
    if q <= 0:
        return 0.0
    re = well.density * q * well.pipe_diameter / (well.viscosity * well.pipe_area)
    per_metre = 0.158 * well.density * (q / well.pipe_area) ** 2 / well.pipe_diameter * re**-0.25
    return per_metre * sum(well.pipe_lengths)


def operating_flow(hz, well=Well(), wear=0.0):
    """Flow in m3/s where the pump delivers exactly what the well needs.
    Returns 0 if the pump cannot lift the fluid."""
    def surplus(q):
        bottom = well.reservoir_pressure - q / well.productivity
        gain = well.density * G * head(q, hz, well, wear)
        need = well.wellhead_pressure + well.density * G * well.depth + friction(q, well)
        return bottom + gain - need

    top = well.reservoir_pressure * well.productivity    # flow at zero bottomhole pressure
    if surplus(0) <= 0:
        return 0.0
    if surplus(top) >= 0:
        return top                                       # limited by the reservoir
    return brentq(surplus, 0, top)


def hydraulic_power(q, hz, well=Well(), wear=0.0):
    return well.density * G * head(q, hz, well, wear) * q
