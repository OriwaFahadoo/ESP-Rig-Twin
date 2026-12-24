# Abstract, version 4 (draft, 24 December 2026)

*243 words. IEOM's template allows 250, but its authors page says 200.*

**Title:** When Is a Pump Warning Worth Moving a Shared Rig? A Simulation Study of Offshore Oil Wells

**Authors:** [names, Qatar University]. A student must be first author.

Many offshore oil wells rely on electric submersible pumps. Replacing a failed pump usually requires a rig, and the same rig may also be needed for drilling. In a published offshore Qatar case, wells without backup pumps were estimated to lose three months of production on average before the shared rig became available. Commercial tools can now warn of pump failures, but a false alarm can lead to replacing a working pump while other wells wait. No open model was found that combines pump warnings with a rig shared between drilling and repairs. This study asks how reliable and how early a warning must be before the rig should act on it.

A discrete-event simulation is developed for a hypothetical field with 50 wells, six platforms and one rig. Pumps fail through electrical insulation aging or mechanical wear. Rig policies range from waiting for failure to acting on every warning, with selective policies in between that consider well output and pending drilling work. Costs include lost production, pump replacement and drilling delay. Backup pumps are tested as an alternative.

Early runs with assumed inputs suggest that acting on every warning can cost more than waiting when false alarms are frequent, even when every failure is predicted. The model is checked against queueing theory, and its waiting time is compared with the published case. The main outcome is a decision map showing which policy costs least for different false alarm rates and warning times.

**Keywords:** discrete-event simulation, predictive maintenance, electric submersible pump, rig scheduling, decision support

---

**Changes from version 2**
- The Qatar sentence now says what SLB's page says: an estimate for wells without backup pumps, not a measured loss.
- The early-runs sentence is now about acting on every warning, not about warnings in general.
- Parts that are now built are in the present tense.

**Before submitting**
- [ ] Add author names, emails, affiliations and short biographies
- [ ] The early-runs sentence rests on `docs/results.md`, which uses assumed inputs. The model's average wait is 56 days, against the published three months, so say "compared", never "validated".
