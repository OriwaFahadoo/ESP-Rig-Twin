# ESP Rig Twin: project guide

Read this first. It holds the current state of the project, for the team and for any AI assistant working in this repo. **Keep it current:** when something here stops being true, change it in the same commit.

*Last updated: 24 December 2026*

## The project in one minute

**Working title:** When Is a Pump Warning Worth Moving a Shared Rig? A Simulation Study of Offshore Oil Wells

An offshore oil field has 50 wells with electric submersible pumps (ESPs) and **one rig**, which both drills new wells and replaces failed pumps. A failed well waits for the rig and produces nothing. A warning lets the rig come early, but a false alarm throws away a working pump and delays other wells.

**Research question:** when one rig must both drill wells and replace failed pumps, how reliable and how early must a warning be before the rig should act on it?

**Main output:** a decision map. False alarms run across, warning time runs up, and the colour shows the cheapest rule: wait for failure, act on every warning, or act selectively.

**What is new:** vendors sell failure prediction, and there is a large literature on rig scheduling. We have not found an open model that joins them for ESP wells sharing one rig. Say "we have not found", never "first" or "nobody has done".

**The question changed on 24 December 2026.** It used to ask only how accurate prediction must be. The code still reflects the old version: see the next table.

## Deadlines

| Date | What |
| --- | --- |
| 25 Dec 2026 | Abstract due, IEOM Gulf Student Simulation Competition |
| 5 Jan 2027 | Our own date: model frozen |
| 14 Jan 2027 | Our own date: paper submitted |
| 15 Jan 2027 | Camera-ready paper due |
| 20–21 Jan 2027 | Presentation, Qatar University, Doha |

What to build is in `docs/simulation_plan.md`. Who does it is in `docs/plan.md`.

## Built and planned

| Part | State |
| --- | --- |
| Rig and field simulation, `simpy_model/field.py` | **Built**, tested |
| Rules "wait" (`reactive`) and "act on every warning" (`alarm`) | **Built** |
| Pump and well operating point, `physics/well.py` | **Built**, tested |
| Motor circuit and cable drop, `physics/motor.py` | **Built**, tested |
| Policy comparison and accuracy sweep, `analysis/compare.py` | **Built**, but answers the old question |
| Cost of drilling delay | Planned, step 1 |
| Selective rule, with tuned cutoffs | Planned, step 2 |
| Electrical and mechanical failure clocks | Planned, step 3 |
| Backup-pump scenario | Planned, step 4 |
| Decision map and break-even formula | Planned, steps 6 and 7 |
| Plant Simulation model | Optional, after 5 January |
| Machine learning, synthetic sensor data | Dropped from this version |

The physics and the field model are **not connected yet**. Pump lives come from an assumed Weibull distribution, and warnings come from a random stand-in.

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
| `docs/simulation_plan.md` | **What to build, in order, with checks and dates** |
| `docs/plan.md` | Tasks by role |
| `docs/model.md` | Rules and simplifications of the field model |
| `docs/physics/` | Equations, derivations and circuits (LaTeX and PDF) |
| `docs/data_formats.md` | File formats shared between the parts |
| `docs/plantsim.md` | Optional Plant Simulation model |
| `research/` | Papers, current approaches, references |
| `equipment/` | How each piece of equipment works, key numbers, datasheets |
| `reports/` | Abstract, paper outline |

## Rules

1. Every number goes in `params/field.yaml` with a source or the word `assumed`.
2. Use SI units in `physics/` and days in the field model. Name any other unit in the variable.
3. Every random draw comes from the seed, so all rules face the same pumps.
4. Tune the selective rule on one set of random numbers and test it on another.
5. Never tune the model to a validation target and then call it validation.
6. Report differences between rules with 95% confidence intervals, and mark ties as ties.
7. Say "assumed inputs" wherever results appear. Do not quote savings in dollars as findings.
8. Add a test with every new model part.
9. Do not commit PDFs from publishers or vendors. They go in the ignored folders.

## Decisions

| Decision | Why |
| --- | --- |
| Compare three rules only | They are the choices an operator has |
| Describe warnings by their quality, with no trained model | The question is what a warning is worth, not how to make one |
| Two failure clocks, electrical and mechanical | They set how risk rises with age and how early a warning can come |
| Failure clocks run first and write a table. The rig model only reads it. | Every rule then sees identical pumps |
| SimPy is the main model | It runs anywhere. Plant Simulation is an optional cross-check. |
| One hypothetical field | The published case is motivation, not a field we claim to reproduce |

## Known problems

1. **Drilling delay is not costed.** This flatters acting on warnings. An early prototype outside this repo suggests that costing it can reverse the result at 0.1 false alarms per pump-year.
2. **The physics does not affect any result yet.**
3. **The wait does not match the published case.** Reactive repair gives about 27 days, against about 3 months. Likely causes: long drilling campaigns, pump life, or time to mobilise and get parts. Find evidence before changing it.
4. **Pump life needs a real source.** The open Kuwait study reports values that look too short for our field. See `research/papers.md`. Whether offshore pumps wear out or fail at random is also unproven, which is why the map has two panels.
5. **Backup pumps are not modelled.**
6. **Deferred oil is counted as lost.** Some would be produced later.
7. **The example well is too big.** `physics/well.py` gives about 9,000 bbl/d of liquid, while the field model assumes 1,000–3,000 bbl/d of oil.
8. **The example motor does not suit the well.** It is a 900 hp four-pole machine. The published well's pump has a 162.5 kW motor. For a smaller well, the 70 kW two-pole motor in `equipment/README.md` is the best candidate so far.

## Facts to get right

- **The case:** offshore field near Qatar, 6 production platforms, more than 50 ESP wells, one rig, USD 120,000 per rig day, USD 3–5 million per ESP workover. [SLB case study](https://www.slb.com/resource-library/case-study/al/dual-esp-nine-wells-qatar-cs)
- That field now has 47 wells with a backup pump. Use it as motivation for the shared-rig problem, and test backup pumps as a scenario.
- The case page does not say whether the workover cost includes rig days. Do not add both.
- Published false alarm rates often count healthy pumps flagged, not alarms per pump per year. Convert them before placing a product on the map.

## Log

- **24 Dec 2026:** Question changed to when a warning is worth moving the rig. Documents updated, code not yet. Added `docs/simulation_plan.md`.
- **24 Dec 2026:** First field model, physics functions, tests, research library and physics reference.
