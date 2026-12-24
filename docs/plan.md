# Team plan

Three roles. Write your names in.

| Role | Name | Owns | Computer |
| --- | --- | --- | --- |
| Mechanical |  | Pump, well, wear, Amesim check, CAD | Windows |
| Electrical |  | Motor, cable, insulation, electrical sensors | Mac or Windows |
| Computer science |  | Data, prediction, SimPy, statistics | Mac |
| Shared |  | Plant Simulation, paper, poster | Windows |

## By 25 December
- [ ] Submit the abstract (`reports/abstract.md`)
- [ ] Email IEOM: late registration, and upgrading the abstract to a full paper
- [ ] Install Plant Simulation (student) and open a sample model

## 26–31 December: physics
- [ ] **Mechanical:** resize the well in `physics/well.py` to 1,000–3,000 bbl/d of oil
- [ ] **Mechanical:** add wear, scale and gas over time (physics reference, section 7)
- [ ] **Electrical:** find parameters for a two-pole ESP motor that suits that well
- [ ] **Electrical:** add winding temperature and insulation aging (section 6)
- [ ] **CS:** choose a pump-life source and fit the Weibull distribution
- [ ] **Shared:** Plant Simulation skeleton running on a dummy scenario file

## 1–5 January: data and prediction
- [ ] **CS + both:** generate daily sensor data for 50 wells, using the real gauge accuracy in `equipment/README.md`
- [ ] **CS:** train the prediction model, with a survival-only baseline to beat
- [ ] **CS:** export scenario files (`docs/data_formats.md`)
- [ ] **Shared:** all four policies in Plant Simulation
- [ ] **Mechanical:** check one well in Simcenter Amesim (optional)

## 6–10 January: experiments
- [ ] **CS:** make the SimPy model read scenario files; add backup pumps and spare lead times
- [ ] **All:** resolve the waiting-time mismatch with evidence
- [ ] **All:** cost the drilling delay
- [ ] **Shared:** compare Plant Simulation with SimPy on the same files
- [ ] **CS:** full experiment, confidence intervals, break-even curve

## 11–15 January: paper
- [ ] Each role writes its own method section (`reports/paper_outline.md`)
- [ ] Swap sections and review
- [ ] Faculty review, if someone agrees
- [ ] Submit the camera-ready version

## Working together
- Pull before you start and push when you stop.
- Use a branch for anything that might break `pytest`.
- Changing a file format means updating `docs/data_formats.md` and telling the other two.
