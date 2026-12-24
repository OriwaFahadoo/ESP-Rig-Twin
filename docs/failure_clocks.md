# Failure clocks

*Code: `physics/clocks.py`. Tests: `tests/test_clocks.py`. Output: `params/pump_lives.csv`.*

Each pump has two clocks. It fails when the first one runs out. The rig model only reads the resulting table of pump lives, so every rule faces identical pumps.

## The well and motor behind them

The published example well was too large for our field, so its flow was scaled down and its head kept. It now makes about 3,800 bbl/d of liquid. At 50% water (assumed), that is about 1,900 bbl/d of oil, inside the 1,000–3,000 range of the rig model. The motor is a 110 kW two-pole machine that uses the per-unit circuit of the published 900 hp motor. A small motor would really have somewhat higher resistance, so its losses are probably understated.

## Mechanical clock: wear

Lost head grows in a straight line: `w = k t`. The rate `k` differs from pump to pump. The pump has failed when `w` reaches 25% (assumed).

## Electrical clock: insulation

Insulation life halves for every 10 °C hotter. This is a common rule of thumb, stated for example in the [US Department of Energy motor tip sheet](https://www1.eere.energy.gov/manufacturing/tech_assistance/pdfs/extend_motor_operlife_motor_systemts3.pdf). Damage adds up every day:

`damage = ∫ 2^((T − T0)/10) dt`, and the motor fails when damage uses up its insulation life.

Winding temperature is the fluid temperature plus a rise. The rise grows with motor loss and falls with flow past the motor (power 0.8, the usual exponent for turbulent flow).

## What is fitted and what is assumed

Two numbers are fitted: the typical speed of each clock. They are set so that
1. the average pump life is 3.5 years, and
2. 61% of failures are electrical, the share in the Kuwait study.

Matching these two numbers is therefore **not** a validation. Everything else is in `params/field.yaml`, mostly marked `assumed`.

## What came out

| Result | Value |
| --- | --- |
| Weibull shape of the lives, with the base spread between pumps | 2.2 (pumps wear out) |
| The same, with twice the spread | about 1.2 (close to random) |
| Winding temperature rise, new pump and worn pump | 40.0 °C and 40.2 °C |
| Wear failures whose pressure sign shows at least 60 days ahead | about 90% |
| Insulation failures whose temperature sign shows at least 60 days ahead | none |

**1. How different the pumps are decides whether they "wear out" or "fail at random".** We have no data on this spread for the Gulf, so the decision map has one panel for each case.

**2. The link between the clocks hardly matters.** We expected a worn pump to cool its motor less and age it faster. It does move less fluid, but it also loads the motor less, and the two effects cancel. This idea was in the plan, and the model does not support it.

**3. Pressure and temperature cannot see insulation ageing.** In this model, a gauge that watches only these two signs could warn of wear failures but not of insulation failures. With 61% electrical failures, it would catch only about a third of all failures. Catching 60%, our base value, needs another sign, such as current leakage. That sign is not modelled because we found no source for how it grows.

## Weak points to admit

- Real pumps also fail from cables, seals, gas and sand slugs. These are left out.
- The Kuwait share is from onshore wells, and its failure count looks too high to be pump replacements only.
- The pressure sign assumes that nothing else in the well changes. In a real well, falling reservoir pressure and changing water cut would hide part of it, so 90% is an upper limit.
