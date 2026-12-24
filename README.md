# ESP Rig Twin

**An open simulation of an offshore oil field that asks: when is a pump warning worth moving the only rig?**

> **Status: early development (started December 2026).** The simulation runs and is tested. Its inputs are not calibrated yet, so the results below are illustrative. See the [roadmap](#roadmap).

## The problem

Electric submersible pumps (ESPs) lift oil from wells. When one fails offshore, the well can stay shut until a rig is free to replace the pump. In a [published case from offshore Qatar](https://www.slb.com/resource-library/case-study-with-navigation/al/dual-esp-nine-wells-qatar-cs), one rig handled both drilling and pump replacements, and the operator estimated that a failed well without a backup pump would wait about three months.

Commercial tools can predict pump failures. Acting on a warning has a price: a false alarm throws away a working pump and takes the rig away from other wells. A warning can also come too late for a busy rig.

**Our question:** when one rig must both drill wells and replace failed pumps, how reliable and how early must a warning be before the rig should act on it? We have not found an open model that answers this.

## First illustrative results

![Decision map](results/decision_map.png)

With these assumed inputs:

- **What the rig does with a warning can matter as much as how good the warning is.**
- If waiting new wells go before warned wells, acting on every warning is cheapest or tied everywhere on the map. This needs 30 days of planning per job and two new wells a year. Under other conditions, for example with less of either, waiting is cheaper in some cases, mostly when pumps fail at random and false alarms are common.
- If warned wells go first, 0.2 or more false alarms per pump per year overload the rig when warnings come 60 days ahead or more. Being selective or waiting is then cheaper.
- Backup pumps on most wells help more than even perfect warnings, before the extra price of the backup.

All results, including those that go against the idea: [`docs/results.md`](docs/results.md).

## Quick start

Requires Python 3.12.

```bash
git clone https://github.com/OriwaFahadoo/ESP-Rig-Twin.git
cd ESP-Rig-Twin
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest                           # run the tests
python -m physics.clocks         # recreate the pump lives
python -m analysis.experiments   # recreate the results (about 13 minutes on 4 cores)
python -m analysis.figures       # redraw the figures
```

Or run one simulation from Python:

```python
from simpy_model import simulate

result = simulate(policy="alarm", seed=2027)
print(result.mean_wait, result.cost_usd)
```

## What the project does

1. **Models two ways a pump fails:** mechanical, from pump wear, and electrical, from motor heat and insulation aging. Each sets how long a pump lasts and how early a warning could come.
2. **Simulates the field:** 50 wells, 6 platforms, 1 shared rig and a drilling queue, with a cost for delayed drilling.
3. **Compares three rules** for acting on a warning, at different false alarm rates and warning times.
4. **Tests backup pumps** as a scenario.

The main output is a **decision map** showing which rule costs least, and where the answer is too close to call.

| Rule | What the rig does | State |
| --- | --- | --- |
| Wait | Replaces failed pumps only | Built (`reactive`) |
| Act on every warning | Also replaces every pump with a warning | Built (`alarm`) |
| Act selectively | Goes to a warned well only when the expected benefit is greater than the expected cost | Built (`selective`) |

The code also has a fixed-age rule (`interval`) and a same-platform rule (`opportunistic`) from the first version.

## How it fits together

```
params/field.yaml
      |
      v
physics/  ->  pump life table  ->  simpy_model/  ->  analysis/  ->  results/
```

The failure clocks in `physics/clocks.py` give the pump lives that `simpy_model/` uses. **Everything runs without any Siemens software.** A second model in Siemens Plant Simulation is an optional cross-check.

## Repository layout

| Path | Contents |
| --- | --- |
| [`CLAUDE.md`](CLAUDE.md) | **Project guide: current state, rules, decisions and known problems** |
| [`docs/results.md`](docs/results.md) | **Results, with figures** |
| [`docs/rig_rules.md`](docs/rig_rules.md) | How the rig treats warnings, and why |
| [`docs/judge_questions.md`](docs/judge_questions.md) | Likely questions and short answers |
| [`docs/simulation_plan.md`](docs/simulation_plan.md) | The plan the model was built from |
| [`docs/plan.md`](docs/plan.md) | Tasks for the three team roles |
| `params/field.yaml` | Every input value, marked with its source or as an assumption |
| `simpy_model/` | Field and rig simulation |
| `physics/` | Pump, well, motor and cable models |
| `analysis/`, `results/` | Experiments, figures and their outputs |
| `tests/` | Automated tests |
| [`docs/`](docs) | Model rules, data formats, optional Plant Simulation model |
| [`docs/physics/esp_physics.pdf`](docs/physics/esp_physics.pdf) | Equations, derivations and circuits |
| [`research/`](research) | Reading list, current approaches, references |
| [`equipment/`](equipment) | How each part works, key numbers, datasheet links |
| [`reports/`](reports) | Abstract draft and paper outline |

## Roadmap

- [x] Research question and model design
- [x] Initial parameter file
- [x] First SimPy field model with four rig policies
- [x] Check against M/G/1 queueing theory
- [x] Steady-state pump, well, motor and cable models
- [x] Cost of drilling delay
- [x] Selective rule, fixed in advance
- [x] Mechanical and electrical failure models, connected to the field model
- [x] Backup-pump scenario
- [x] Extreme-case checks
- [ ] Comparison with published pump life
- [x] Decision map, sensitivity and break-even formula
- [ ] Optional: Plant Simulation cross-check

## Checks

- **Done:** the rig wait matches queueing theory in a simplified case. This checks the code, not reality.
- **Done:** extreme cases, such as no failures, perfect warnings and useless warnings.
- **Planned:** compare pump lives with other published field data. The average life is fitted to a published 3 to 4 years, so matching that figure is not an independent check.
- **Known gap:** the operator in the Qatar case estimated a wait of about three months, and the base case gives 56 days. [Results](docs/results.md) explain the likely causes.

## Limitations

- No operator data is used. Warnings are described by how many failures they catch, how often they are false and how early they come. They do not come from a real prediction tool.
- Pump lives come from simple models of wear and motor heat. Their speed is fitted to a published average life (3 to 4 years, one field offshore Abu Dhabi) and a share of electrical failures, and the spread between pumps is assumed.
- We study one hypothetical field.
- Many inputs are assumptions, marked as such in `params/field.yaml`.
- This is a research and teaching tool, not a basis for real operating decisions.

## Team

Electrical and mechanical engineering students at Qatar University. The project is being prepared for the IEOM Gulf Student Simulation Competition 2027 in Doha.

This is an independent student project. It is not affiliated with or endorsed by Siemens, SLB or any oil and gas operator.

## Contributing

Questions, corrections and better parameter sources are welcome. Please open an issue.

## Licence

Code is released under the [MIT Licence](LICENSE). Papers in `research/papers/open/` keep their own licences. Siemens software is not included and has its own licence terms.
