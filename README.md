# ESP Rig Twin

**An open digital twin of an offshore oil field that asks: how accurate must pump failure prediction be before it is worth acting on?**

> **Status: early development (started December 2026).** A first field simulation runs and is tested. Its inputs are not calibrated yet, so the numbers below are illustrative. See the [roadmap](#roadmap).

## The problem

Electric submersible pumps (ESPs) lift oil from wells. When one fails offshore, the well can stay shut until a rig is free to replace the pump. In a [published case from offshore Qatar](https://www.slb.com/resource-library/case-study/al/dual-esp-nine-wells-qatar-cs), one rig handled both drilling and pump replacements, and a failed well waited about three months.

Commercial tools can predict pump failures. We have not found an open model that shows what to do with those predictions when there is only one rig, or how good they must be to save money. False alarms matter too, because each one uses up rig time.

## First illustrative result

![Saving and drilling delay against prediction quality](results/sweep.png)

With these assumed inputs, too many false alarms wipe out the benefit of prediction. At 0.3 false alarms per pump-year, acting on predictions costs more than waiting for failures, even when every failure is predicted. The rig also falls years behind on drilling. These findings may change once the model is calibrated.

## Quick start

Requires Python 3.12.

```bash
git clone https://github.com/OriwaFahadoo/ESP-Rig-Twin.git
cd ESP-Rig-Twin
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest                           # run the tests
python -m analysis.compare       # recreate the results and figure
```

Or run one simulation from Python:

```python
from simpy_model import simulate

result = simulate(policy="alarm", seed=2027)
print(result.mean_wait, result.cost_usd)
```

## What the full project will do

1. **Simulates pump and motor aging:** wear, scale, gas, winding temperature and insulation life.
2. **Generates a synthetic field:** 50 wells over 10 years, with daily sensor data.
3. **Predicts failures:** remaining useful life, with uncertainty.
4. **Simulates the field:** 6 platforms, 1 shared rig and a drilling queue.
5. **Compares four rig policies** at several levels of prediction accuracy.

The main output will be a **break-even accuracy curve**: the prediction quality at which each policy starts to beat repairing pumps after they fail.

| Policy | What the rig does next |
| --- | --- |
| P1 Reactive | Repairs failed wells only |
| P2 Fixed interval | Also replaces pumps past a set age |
| P3 Prediction threshold | Also replaces pumps predicted to fail soon |
| P4 Prediction + opportunistic | As P3, and services other at-risk wells on the same platform before moving |

## How it fits together

```
params/field.yaml
      |
      v
physics/  ->  ml/  ->  scenarios/*.csv  ->  simpy_model/  ->  results/*.csv  ->  analysis/
                                        ->  plantsim/     ->
```

The field model will be built twice, in SimPy and in Siemens Plant Simulation, so each can be checked against the other. **The SimPy version is intended to run without any Siemens software.**

## Repository layout

| Path | Contents |
| --- | --- |
| [`CLAUDE.md`](CLAUDE.md) | **Project guide: current state, rules, decisions and known problems** |
| [`docs/plan.md`](docs/plan.md) | Tasks for the three team roles |
| `params/field.yaml` | Every input value, marked with its source or as an assumption |
| `simpy_model/` | Field and rig simulation |
| `physics/` | Pump, well, motor and cable models |
| `analysis/`, `results/` | Policy comparison and its outputs |
| `tests/` | Automated tests |
| [`docs/`](docs) | Model rules, data formats, Plant Simulation plan |
| [`docs/physics/esp_physics.pdf`](docs/physics/esp_physics.pdf) | Equations, derivations and circuits |
| [`research/`](research) | Reading list, current approaches, references |
| [`equipment/`](equipment) | How each part works, key numbers, datasheet links |
| [`reports/`](reports) | Abstract draft and paper outline |

The `ml/`, `scenarios/` and `plantsim/` parts shown above are planned.

## Roadmap

- [x] Research question and model design
- [x] Initial parameter file
- [x] First SimPy field model with four rig policies
- [x] Check against M/G/1 queueing theory
- [x] Steady-state pump, well, motor and cable models
- [ ] Pump wear and insulation aging over time
- [ ] Calibration to published pump run lives
- [ ] Synthetic field data
- [ ] Failure prediction model
- [ ] Backup pumps and spare lead times in the field model
- [ ] Plant Simulation field model
- [ ] Validation and cross-check of the two field models
- [ ] Experiments and break-even curve

## Planned validation

- Reproduce the wait of about three months in the published Qatar case. The current uncalibrated model gives about 27 days.
- Compare simulated pump run lives with published field data.
- Compare the SimPy and Plant Simulation results.

## Limitations

- No operator data is used. Predictions currently come from a simple stand-in, not a trained model.
- Drilling delay is reported but not included in the cost.
- Many inputs are assumptions, marked as such in `params/field.yaml`.
- This is a research and teaching tool, not a basis for real operating decisions.

## Team

Electrical engineering, computer science and mechanical engineering students at Qatar University. The project is being prepared for the IEOM Gulf Student Simulation Competition 2027 in Doha.

This is an independent student project. It is not affiliated with or endorsed by Siemens, SLB or any oil and gas operator.

## Contributing

Questions, corrections and better parameter sources are welcome. Please open an issue.

## Licence

Code is released under the [MIT Licence](LICENSE). Papers in `research/papers/open/` keep their own licences. Siemens software is not included and has its own licence terms.
