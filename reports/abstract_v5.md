# Abstract, version 5 (draft, 24 December 2026)

*200 words. Fits every IEOM limit. Recommended for submission.*

**Title:** When Is a Pump Warning Worth Moving a Shared Rig? A Simulation Study of Offshore Oil Wells

**Authors:** [names, Qatar University]. A student must be first author.

Many offshore oil wells rely on electric submersible pumps, and replacing one usually requires a rig that may also be needed for drilling. In a published offshore Qatar case, wells without backup pumps were estimated to lose three months of production on average. Commercial tools can warn of failures, but a false alarm can lead to replacing a working pump. No open model was found that combines pump warnings with a rig shared between drilling and repairs. This study asks how reliable and how early a warning must be before the rig should act.

A discrete-event simulation is developed for a hypothetical field with 50 wells, six platforms and one rig. Pumps fail through insulation aging or mechanical wear. Policies range from waiting for failure to acting on every warning, with selective policies in between. Costs include lost production, pump replacement and drilling delay. Backup pumps are also tested.

Early runs with assumed inputs suggest that acting on every warning can cost more than waiting when false alarms are frequent. The model is checked against queueing theory and compared with the published waiting time. A decision map shows which policy costs least for different false alarm rates and warning times.

**Keywords:** discrete-event simulation, predictive maintenance, electric submersible pump, rig scheduling, decision support

---

**Changes from version 3**
- The Qatar sentence now says what SLB's page says: an estimate for wells without backup pumps, not a measured loss.
- The early-runs sentence is now about acting on every warning, not about warnings in general.
- Parts that are now built are in the present tense.

**Before submitting**
- [ ] Add author names, emails, affiliations and short biographies
- [ ] The early-runs sentence rests on `docs/results.md`, which uses assumed inputs. The model's average wait is 56 days, against the published three months, so say "compared", never "validated".
