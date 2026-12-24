# ESP Rig Twin: project guide

Read this first. It holds the current state of the project, for the team and for any AI assistant working in this repo. **Keep it current:** when something here stops being true, change it in the same commit.

*Last updated: 24 December 2026*

## The project in one minute

**Working title:** When Is a Pump Warning Worth Moving a Shared Rig? A Simulation Study of Offshore Oil Wells

An offshore oil field has 50 wells with electric submersible pumps (ESPs) and **one rig**, which both drills new wells and replaces failed pumps. A failed well waits for the rig and produces nothing. A warning lets the rig come early, but a false alarm throws away a working pump and delays other wells.

**Research question:** when one rig must both drill wells and replace failed pumps, how reliable and how early must a warning be before the rig should act on it?

**Main output:** a decision map. False alarms run across, warning time runs up, and the colour shows the cheapest rule: wait for failure, act on every warning, or act selectively.

**What is new:** vendors sell failure prediction, and there is a large literature on rig scheduling. We have not found an open model that joins them for ESP wells sharing one rig. Neither half is new alone: Bassi et al. (2012) schedule offshore rigs that drill and repair, and Accioly and Chiyoshi (1998) simulated rigs replacing ESPs. Neither is described as using warnings. See `research/current_approaches.md`. Say "we have not found", never "first" or "nobody has done".

**What we found so far (assumed inputs):** what the rig does with a warning can matter as much as how good the warning is. If drilling goes before warnings, acting on every warning is cheapest or tied everywhere on the map. **This holds for 30 days of planning and 2 new wells a year.** Under other conditions, for example with less of either, waiting can be cheaper, mostly with random failures and many false alarms. If warnings go first, false alarms can overload the rig. The first version said "never act at 0.2 false alarms or more". **That is withdrawn**, so do not repeat it without naming the order of work.

**The question changed on 24 December 2026.** It used to ask only how accurate prediction must be. The code now answers the new question. `analysis/compare.py` keeps the old study for the record.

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
| Policy comparison and accuracy sweep, `analysis/compare.py` | **Built**, answers the old question |
| Cost of drilling delay, planning time, drilling campaigns | **Built**, tested |
| Order of work (drilling or warnings first), warnings that run out, uneven warning times | **Built**, tested |
| Selective rule: one scale, with a break-even point fixed in advance | **Built**, tested |
| Electrical and mechanical failure clocks, `physics/clocks.py` | **Built**, tested. Mostly assumed inputs. |
| Backup-pump scenario | **Built**, tested |
| Decision map, break-even formula, sensitivity, `analysis/experiments.py` | **Built**. Results in `docs/results.md`. |
| Plant Simulation model | Optional, after 5 January |
| Machine learning, synthetic sensor data | Dropped from this version |

The failure clocks write `params/pump_lives.csv`, and the experiments read pump lives from it. Warnings are still a random stand-in with a set quality. `FieldConfig.from_yaml()` alone uses the assumed Weibull lives.

## Commands

```bash
pip install -r requirements.txt
pytest                         # must pass before every push
python -m physics.clocks        # rebuild params/pump_lives.csv
python -m analysis.experiments # rebuild results/*.csv (about 13 minutes on 4 cores)
python -m analysis.figures     # redraw the figures
python -m analysis.compare     # the first study (about 15 seconds)
bash research/download.sh      # fetch papers and datasheets to your computer
```

## Where things are

| Path | Contents |
| --- | --- |
| `params/field.yaml` | Every model input, with its source or `assumed` |
| `physics/`, `simpy_model/`, `analysis/` | Code |
| `results/` | Generated files. Never edit by hand. |
| `docs/simulation_plan.md` | **What to build, in order, with checks and dates** |
| `docs/results.md` | **Results, with figures** |
| `docs/rig_rules.md` | How the rig treats warnings, and why |
| `docs/judge_questions.md` | Likely questions, short answers and evidence |
| `docs/failure_clocks.md` | How pump lives are made, and what is assumed |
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
4. The selective rule is fixed in advance at θ = 1. Anything chosen from runs, such as the best θ, is chosen on one set of random numbers and tested on another.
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
| The selective rule is one scale with its middle point fixed in advance | With free cutoffs it could copy the other two rules and never lose |
| 30 days of planning before a pump job in the base case | A rig job is not ready the day a pump fails. The value is assumed, and it was set before seeing results. |
| Drilling goes before warned wells, and a warning runs out after 1.5 times its stated time | Certain losses come before possible ones. Reasons, and what we knew when choosing, are in `docs/rig_rules.md`. The other settings are always reported beside it. |
| Failure clocks run first and write a table. The rig model only reads it. | Every rule then sees identical pumps |
| SimPy is the main model | It runs anywhere. Plant Simulation is an optional cross-check. |
| One hypothetical field | The published case is motivation, not a field we claim to reproduce |

## Known problems

1. **Most inputs are assumed.** The order of work, planning time and workover time move the answer most.
2. **The wait is still shorter than the published case.** The base case gives 56 days, against the operator's estimate of about 3 months for wells without a backup pump. Planning time and drilling campaigns together give 88 days, but both values are assumed, so this is an explanation and not a validation.
3. **Pump life rests on one abstract.** Kuramata 2009 gives 3 to 4 years for a field offshore Abu Dhabi, without saying how it was calculated. Whether offshore pumps wear out or fail at random is unproven, which is why the map has two panels.
4. **The selective rule is too careful in the base case.** It ignores that false warnings can run out and that old pumps have less life left. It also ignores failures that will arrive while the rig is busy, so it can lose to waiting when warnings go before drilling.
5. **The extra price of a backup pump is unknown.** We report the price at which it stops paying.
6. **Deferred oil is counted as lost.** Some would be produced later.
7. **Cancelled planning is free in the model.** This favours acting, most of all for short warnings and many false alarms. Section 2 of `docs/results.md` gives the cost at which acting stops paying.
8. **Workovers may take longer than assumed.** Offshore jobs in Brazil averaged about 20 days (Santos et al. 2023, all job types). With that, one rig is full even without warnings.
9. **The scaled motor is an approximation.** It keeps the per-unit circuit of a much larger motor, so its losses are probably too low.

## Facts to get right

- **The case:** offshore field near Qatar, 6 production platforms, more than 50 ESP wells, one rig, USD 120,000 per rig day, USD 3–5 million per ESP workover. [SLB case study](https://www.slb.com/resource-library/case-study-with-navigation/al/dual-esp-nine-wells-qatar-cs)
- That field now has 47 wells with a backup pump. Use it as motivation for the shared-rig problem, and test backup pumps as a scenario.
- The case page does not say whether the workover cost includes rig days. Do not add both.
- Published false alarm rates often count healthy pumps flagged, not alarms per pump per year. Convert them before placing a product on the map.

## Log

- **24 Dec 2026, night:** An independent check showed that the first main result came from two rules in the code. Both are now settings, all experiments were rerun, and the main message changed. Added published pump life, workover times and 27 checked references.
- **24 Dec 2026, evening:** Built steps 1 to 7 of the simulation plan. The share of failures caught is now 60%. Added results and judge questions.
- **24 Dec 2026:** Question changed to when a warning is worth moving the rig. Documents updated, code not yet. Added `docs/simulation_plan.md`.
- **24 Dec 2026:** First field model, physics functions, tests, research library and physics reference.
