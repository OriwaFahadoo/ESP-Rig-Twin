# Abstract, version 3 (draft, 24 December 2026)

*199 words. Fits every IEOM limit.*

**Title:** When Is a Pump Warning Worth Moving a Shared Rig? A Simulation Study of Offshore Oil Wells

**Authors:** [names, Qatar University]. A student must be first author.

Many offshore oil wells rely on electric submersible pumps, and replacing one usually requires a rig that may also be needed for drilling. In a published offshore Qatar case, failed wells were estimated to lose three months of production on average while waiting. Commercial tools can warn of failures, but a false alarm can lead to replacing a working pump. No open model was found that combines pump warnings with a rig shared between drilling and repairs. This study asks how reliable and how early a warning must be before the rig should act.

A discrete-event simulation is being developed for a hypothetical field with 50 wells, six platforms and one rig. Pumps will fail through insulation aging or mechanical wear. Policies will range from waiting for failure to acting on every warning, with selective policies in between. Costs will include lost production, pump replacement and drilling delay. Backup pumps will be tested.

Early runs with assumed inputs suggest that frequent false alarms can remove the benefit of warnings. The model will be checked against queueing theory and the published waiting time. A decision map will show which policy costs least for different false alarm rates and warning times.

**Keywords:** discrete-event simulation, predictive maintenance, electric submersible pump, rig scheduling, decision support

---

**Before submitting**
- [ ] Add author names, emails, affiliations and short biographies
- [ ] All three of us agree we can build what this promises
- [ ] Build the policies as one scale: "wait" and "act on every warning" are the two ends of the selective policy. `docs/simulation_plan.md` still treats them as three separate rules.
- [ ] The "early runs" sentence rests on `results/sweep.csv`, which uses assumed inputs and does not cost drilling delay.
