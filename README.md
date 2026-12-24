# ESP Rig Twin

**An open digital twin of an offshore oil field that asks: how accurate must pump failure prediction be before it is worth acting on?**

> **Status: early development (started December 2026).** The design is complete and the models are being built. There are no results yet. See the [roadmap](#roadmap).

## The problem

Electric submersible pumps (ESPs) lift oil from wells. When one fails offshore, the well can stay shut until a rig is free to replace the pump. In a [published case from offshore Qatar](https://www.slb.com/resource-library/case-study/al/dual-esp-nine-wells-qatar-cs), one rig handled both drilling and pump replacements, and a failed well waited about three months.

Commercial tools can predict pump failures. We have not found an open model that shows what to do with those predictions when there is only one rig, or how good they must be to save money. False alarms matter too, because each one uses up rig time.

## What this project does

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

The field model is built twice, in SimPy and in Siemens Plant Simulation, so each can be checked against the other. **The SimPy version is intended to run without any Siemens software.**

## Repository layout

| Folder | Contents |
| --- | --- |
| `params/` | Every input value, marked with its source or as an assumption |
| `physics/` | Pump, motor and failure models |
| `ml/` | Features and failure prediction |
| `scenarios/` | Failure and alarm tables read by both field models |
| `simpy_model/` | Field and rig model in Python |
| `plantsim/` | Field and rig model in Siemens Plant Simulation |
| `results/` | Simulation outputs |
| `analysis/` | Statistics and figures |
| `docs/` | Design notes |

## Setup

Requires Python 3.12.

```bash
git clone https://github.com/YOUR-USERNAME/esp-rig-twin.git
cd esp-rig-twin
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

On a Mac, LightGBM also needs `brew install libomp`.

Run instructions will be added as each model is released.

## Roadmap

- [x] Research question and model design
- [x] Initial parameter file
- [ ] Pump and motor aging models
- [ ] Calibration to published pump run lives
- [ ] Synthetic field data
- [ ] Failure prediction model
- [ ] SimPy field model
- [ ] Plant Simulation field model
- [ ] Validation and cross-check of the two field models
- [ ] Experiments and break-even curve

## Planned validation

- Reproduce the wait of about three months in the published Qatar case.
- Compare rig waiting times with M/G/1 queueing theory.
- Compare simulated pump run lives with published field data.
- Compare the SimPy and Plant Simulation results.

## Limitations

- All sensor data is synthetic. No operator data is used.
- Many inputs are assumptions, marked as such in `params/field.yaml`.
- This is a research and teaching tool, not a basis for real operating decisions.

## Team

Electrical engineering, computer science and mechanical engineering students at Qatar University. The project is being prepared for the IEOM Gulf Student Simulation Competition 2027 in Doha.

This is an independent student project. It is not affiliated with or endorsed by Siemens, SLB or any oil and gas operator.

## Contributing

Questions, corrections and better parameter sources are welcome. Please open an issue.

## Licence

Code is released under the [MIT Licence](LICENSE). Siemens software is not included and has its own licence terms.
