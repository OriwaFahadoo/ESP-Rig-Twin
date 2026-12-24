# ESP Rig Twin

**An open simulation of an offshore oil field that asks: when is a pump warning worth moving the only rig?**

> **Status: early development (started December 2026).** A first field simulation runs and is tested. Its inputs are not calibrated yet, so the numbers below are illustrative. The research question was sharpened on 24 December 2026 and the code has not caught up yet. See the [roadmap](#roadmap).

## The problem

Electric submersible pumps (ESPs) lift oil from wells. When one fails offshore, the well can stay shut until a rig is free to replace the pump. In a [published case from offshore Qatar](https://www.slb.com/resource-library/case-study/al/dual-esp-nine-wells-qatar-cs), one rig handled both drilling and pump replacements, and a failed well waited about three months.

Commercial tools can predict pump failures. Acting on a warning has a price: a false alarm throws away a working pump and takes the rig away from other wells. A warning can also come too late for a busy rig.

**Our question:** when one rig must both drill wells and replace failed pumps, how reliable and how early must a warning be before the rig should act on it? We have not found an open model that answers this.

## First illustrative result

![Saving and drilling delay against prediction quality](results/sweep.png)

With these assumed inputs, too many false alarms wipe out the benefit of prediction. At 0.3 false alarms per pump-year, acting on predictions costs more than waiting for failures, even when every failure is predicted. The rig also falls years behind on drilling.

**This chart does not count the cost of delayed drilling**, so it makes acting on warnings look better than it is. Adding that cost is the first step of the [simulation plan](docs/simulation_plan.md).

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

1. **Models two ways a pump fails:** mechanical, from pump wear, and electrical, from motor heat and insulation aging. Each sets how long a pump lasts and how early a warning could come.
2. **Simulates the field:** 50 wells, 6 platforms, 1 shared rig and a drilling queue, with a cost for delayed drilling.
3. **Compares three rules** for acting on a warning, at different false alarm rates and warning times.
4. **Tests backup pumps** as a scenario.

The main output will be a **decision map** showing which rule costs least, and where the answer is too close to call.

| Rule | What the rig does | State |
| --- | --- | --- |
| Wait | Replaces failed pumps only | Built (`reactive`) |
| Act on every warning | Also replaces every pump with a warning | Built (`alarm`) |
| Act selectively | Goes to a warned well only when few drilling jobs are waiting and the well produces enough oil | Planned |

The code also has a fixed-age rule (`interval`) and a same-platform rule (`opportunistic`) from the first version.

## How it fits together

```
params/field.yaml
      |
      v
physics/  ->  pump life table  ->  simpy_model/  ->  analysis/  ->  results/
```

The link from `physics/` to `simpy_model/` is planned, not built. **Everything runs without any Siemens software.** A second model in Siemens Plant Simulation is an optional cross-check.

## Repository layout

| Path | Contents |
| --- | --- |
| [`CLAUDE.md`](CLAUDE.md) | **Project guide: current state, rules, decisions and known problems** |
| [`docs/simulation_plan.md`](docs/simulation_plan.md) | What will be built, in what order, and how it is checked |
| [`docs/plan.md`](docs/plan.md) | Tasks for the three team roles |
| `params/field.yaml` | Every input value, marked with its source or as an assumption |
| `simpy_model/` | Field and rig simulation |
| `physics/` | Pump, well, motor and cable models |
| `analysis/`, `results/` | Policy comparison and its outputs (first version of the question) |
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
- [ ] Cost of drilling delay
- [ ] Selective rule, with tuned cutoffs
- [ ] Mechanical and electrical failure models, connected to the field model
- [ ] Backup-pump scenario
- [ ] Extreme-case checks and comparison with published pump life
- [ ] Decision map, sensitivity and break-even formula
- [ ] Optional: Plant Simulation cross-check

## Checks

- **Done:** the rig wait matches queueing theory in a simplified case. This checks the code, not reality.
- **Planned:** extreme cases, such as no failures, no drilling and useless warnings.
- **Planned:** compare pump lives with published field data.
- **Known gap:** the published Qatar case reports a wait of about three months, and the model gives about 27 days. We will report the gap and not tune it away.

## Limitations

- No operator data is used. Warnings are described by how many failures they catch, how often they are false and how early they come. They do not come from a real prediction tool.
- Drilling delay is reported but not yet included in the cost.
- The pump and motor models do not affect any result yet.
- We study one hypothetical field, without backup pumps so far.
- Many inputs are assumptions, marked as such in `params/field.yaml`.
- This is a research and teaching tool, not a basis for real operating decisions.

## Team

Electrical engineering, computer science and mechanical engineering students at Qatar University. The project is being prepared for the IEOM Gulf Student Simulation Competition 2027 in Doha.

This is an independent student project. It is not affiliated with or endorsed by Siemens, SLB or any oil and gas operator.

## Contributing

Questions, corrections and better parameter sources are welcome. Please open an issue.

## Licence

Code is released under the [MIT Licence](LICENSE). Papers in `research/papers/open/` keep their own licences. Siemens software is not included and has its own licence terms.
