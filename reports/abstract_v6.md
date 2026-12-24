# Abstract, version 6 (draft, 24 December 2026)

*200 words. Fits every IEOM limit. Replaces version 5.*

**Title:** When Is a Pump Warning Worth Moving a Shared Rig? A Simulation Study of Offshore Oil Wells

**Authors:** [names, Qatar University]. A student must be first author.

Many offshore wells rely on electric submersible pumps, and replacing one usually requires a rig that may be needed for drilling. In a published offshore Qatar case, wells without backup pumps were estimated to lose three months of production on average. Commercial tools can warn of failures, but a false alarm can lead to replacing a working pump. No open model was found that combines pump warnings with a rig shared between drilling and repairs. This study asks how reliable and how early a warning must be before the rig should act.

A discrete-event simulation is developed for a hypothetical field with 50 wells, six platforms and one rig. Pumps fail through insulation aging or mechanical wear. Policies range from waiting for failure to acting on every warning, with selective policies in between. Costs include lost production, pump replacement and drilling delay. Backup pumps are tested.

Early runs with assumed inputs suggest that the value of acting on warnings depends on the false alarm rate and whether drilling takes priority. The model is checked against queueing theory and compared with the published three-month estimate. A decision map shows which policy costs least for different false alarm rates and warning times.

**Keywords:** discrete-event simulation, predictive maintenance, electric submersible pump, rig scheduling, decision support

---

**Changes from version 5**
- The early-runs sentence follows the corrected model. In the new base case, drilling goes before warned wells, and false alarms do less harm than in the first runs.
- The last check is a comparison with the operator's three-month estimate, which is not a measured waiting time.
- A few words were cut to stay within 200.

**Before submitting**
- [ ] Add author names, emails, affiliations and short biographies
- [ ] The early-runs sentence rests on sections 1 and 2 of `docs/results.md`, second version, which uses assumed inputs. The base case wait is 56 days, against the estimated three months, so say "compared", never "validated".
