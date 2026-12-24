# Team plan

What to build and how to check it is in [`simulation_plan.md`](simulation_plan.md). This page says who does what, and when. Write your names in.

| Role | Name | Owns |
| --- | --- | --- |
| Mechanical |  | Pump, well, the wear clock |
| Electrical |  | Motor, cable, the insulation clock |
| Computer science |  | Rig model, rules, experiments, statistics |
| Shared |  | Paper, talk, optional Plant Simulation model |

## By 25 December
- [ ] **All:** read `reports/abstract.md` and agree we can build what it promises
- [ ] Add names and submit the abstract

## 26–30 December: build
- [ ] **CS:** cost the drilling delay (27 Dec)
- [ ] **CS:** add the selective rule with its two cutoffs (27 Dec)
- [ ] **Mechanical:** resize the well in `physics/well.py` to 1,000–3,000 bbl/d of oil
- [ ] **Mechanical:** wear clock: head loss over time, failure limit, warning time
- [ ] **Electrical:** choose a two-pole motor that suits that well
- [ ] **Electrical:** insulation clock: winding temperature, damage, warning time
- [ ] **CS:** look for a published pump-life curve, as a fallback and for comparison

## 31 December – 5 January: connect and check
- [ ] **CS:** make the rig model read the pump life table (`data_formats.md`)
- [ ] **All, 2 Jan:** do the clocks change the answer? Write down the result either way.
- [ ] **CS:** backup-pump scenario
- [ ] **All:** extreme-case checks
- [ ] **All, 5 Jan:** freeze the model

## 6–9 January: experiments
- [ ] **CS:** tune the selective rule, then run the decision map on different random numbers
- [ ] **CS:** sensitivity runs
- [ ] **Mechanical, Electrical:** mark where each failure cause sits on the map
- [ ] **All:** break-even formula, compared with the simulation
- [ ] **Shared, optional:** Plant Simulation model (`plantsim.md`)

## 10–14 January: paper
- [ ] Each role writes its own method section (`reports/paper_outline.md`)
- [ ] Swap sections and review
- [ ] Faculty review, if someone agrees
- [ ] **14 Jan:** submit. The deadline is 15 January.

## 15–19 January
- [ ] Practise the talk and the questions in `reports/paper_outline.md`

## Working together
- Pull before you start and push when you stop.
- Use a branch for anything that might break `pytest`.
- Changing a file format means updating `data_formats.md` and telling the other two.
