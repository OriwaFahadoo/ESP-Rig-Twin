# ESP Rig Twin: project guide

Read this first. It holds the current state of the project, for the team and for any AI assistant working in this repo. **Keep it current:** when something here stops being true, change it in the same commit.

*Last updated: 24 December 2026*

## The project in one minute

An offshore oil field has 50 wells with electric submersible pumps (ESPs) and **one rig**, which both drills new wells and replaces failed pumps. A failed well waits for the rig and produces nothing.

**Research question:** how accurate must pump failure prediction be before acting on it beats waiting for failures, and which rig policy gets the most from it?

**Main output:** a break-even accuracy curve.

**What is new:** vendors sell failure prediction, and there is a large literature on rig scheduling. We have not found an open model that joins them for ESP wells sharing one rig. Say "we have not found", never "nobody has done".

## Deadlines

| Date | What |
| --- | --- |
| 25 Dec 2026 | Abstract submitted to the IEOM Gulf Student Simulation Competition |
| 15 Jan 2027 | Camera-ready paper |
| 20–21 Jan 2027 | Presentation, Qatar University, Doha |

Tasks and owners are in `docs/plan.md`.

## What works today

| Part | State |
| --- | --- |
| `simpy_model/field.py` | Field and rig simulation, four policies, tested |
| `analysis/compare.py` | Policy comparison and accuracy sweep |
| `physics/well.py` | Pump and well operating point, tested |
| `physics/motor.py` | Motor equivalent circuit and cable drop, tested |
| Degradation over time, synthetic sensor data | Not started |
| Failure prediction model | Not started. Alarms come from a random stand-in. |
| Plant Simulation model | Not started |

The physics and the field model are **not connected yet**. Pump lives in the field model come from an assumed Weibull distribution.

## Commands

```bash
pip install -r requirements.txt
pytest                         # must pass before every push
python -m analysis.compare     # rebuild results/ (about 15 seconds)
bash research/download.sh      # fetch papers and datasheets to your computer
```

## Where things are

| Path | Contents |
| --- | --- |
| `params/field.yaml` | Every model input, with its source or `assumed` |
| `physics/`, `simpy_model/`, `analysis/` | Code |
| `results/` | Generated files. Never edit by hand. |
| `docs/model.md` | Rules and simplifications of the field model |
| `docs/physics/` | Equations, derivations and circuits (LaTeX and PDF) |
| `docs/data_formats.md` | File formats shared by Python and Plant Simulation |
| `docs/plantsim.md` | Plan for the Plant Simulation model |
| `research/` | Papers, current approaches, references |
| `equipment/` | How each piece of equipment works, key numbers, datasheets |
| `reports/` | Abstract, paper outline |

## Rules

1. Every number goes in `params/field.yaml` with a source or the word `assumed`.
2. Use SI units in `physics/` and days in the field model. Name any other unit in the variable.
3. Every random draw comes from the seed, so all policies face the same pumps.
4. Split training and test data **by well**, never by row.
5. Never tune the model to a validation target and then call it validation.
6. Report results with 95% confidence intervals.
7. Do not commit PDFs from publishers or vendors. They go in the ignored folders.

## Decisions

| Decision | Why |
| --- | --- |
| Physics and prediction run first and write tables. The field models only read them. | Both field models then see identical inputs |
| Build the field model in SimPy and in Plant Simulation | Each checks the other, and SimPy runs anywhere |
| Wells are table rows in Plant Simulation | The student licence allows 80 objects |
| Daily time steps with a steady-state motor | Failures develop over months, so electrical transients do not matter |

## Known problems

1. **The model does not match the published wait.** Reactive repair gives about 27 days, against about 3 months in the SLB case. Likely causes: pump life, drilling load, or time to mobilise and get parts. Find evidence for each before changing it.
2. **Drilling delay is not costed.** This makes policies that keep the rig busy look better than they are.
3. **Deferred oil is counted as lost.** Some would be produced later.
4. **The example well is too big.** `physics/well.py` gives about 9,000 bbl/d of liquid, while the field model assumes 1,000–3,000 bbl/d of oil.
5. **The example motor is not from that well.** It is a 900 hp four-pole machine. The well's pump has a 162.5 kW motor.
6. **Pump life needs a real source.** The open Kuwait study reports values that look too short for our field. See `research/papers.md`.

## Facts to get right

- **The case:** offshore field near Qatar, 6 production platforms, more than 50 ESP wells, one rig, USD 120,000 per rig day, USD 3–5 million per ESP workover. [SLB case study](https://www.slb.com/resource-library/case-study/al/dual-esp-nine-wells-qatar-cs)
- **Expect this question:** that field now has 47 wells with a backup pump, so has the problem gone away? Our answer: a backup is a second pump in every well. The model can test how much a backup is worth compared with better prediction. This is why backup pumps are on the task list.
- The case page does not say whether the workover cost includes rig days. Do not add both.

## Log

- **24 Dec 2026:** First field model, physics functions, tests, research library and physics reference.
