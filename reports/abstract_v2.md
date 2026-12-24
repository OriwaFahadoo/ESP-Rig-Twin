# Abstract, version 2 (draft, 24 December 2026)

*243 words. IEOM's template allows 250, but its authors page says 200.*

**Title:** When Is a Pump Warning Worth Moving a Shared Rig? A Simulation Study of Offshore Oil Wells

**Authors:** [names, Qatar University]. A student must be first author.

Many offshore oil wells rely on electric submersible pumps. Replacing a failed pump usually requires a rig, and the same rig may also be needed for drilling. In a published case from offshore Qatar, wells with failed pumps were estimated to lose three months of production on average before the shared rig became available. Commercial tools can now warn of pump failures, but a false alarm can lead to replacing a working pump while other wells wait. No open model was found that combines pump warnings with a rig shared between drilling and repairs. This study asks how reliable and how early a warning must be before the rig should act on it.

A discrete-event simulation is being developed for a hypothetical field with 50 wells, six platforms and one rig. Pumps will fail through electrical insulation aging or mechanical wear. Rig policies will range from waiting for failure to acting on every warning, with selective policies in between that consider well output and pending drilling work. Costs will include lost production, pump replacement and drilling delay. Backup pumps will be tested as an alternative.

Early runs with assumed inputs suggest that frequent false alarms can remove the benefit of warnings, even when every failure is predicted. The model will be checked against queueing theory and compared with the published waiting time. The main outcome will be a decision map showing which policy costs least for different false alarm rates and warning times.

**Keywords:** discrete-event simulation, predictive maintenance, electric submersible pump, rig scheduling, decision support

---

**Before submitting**
- [ ] Add author names, emails, affiliations and short biographies
- [ ] All three of us agree we can build what this promises
- [ ] Build the policies as one scale: "wait" and "act on every warning" are the two ends of the selective policy. `docs/simulation_plan.md` still treats them as three separate rules.
- [ ] The "early runs" sentence rests on `results/sweep.csv`, which uses assumed inputs and does not cost drilling delay.
