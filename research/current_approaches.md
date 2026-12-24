# Current approaches

## Summary

| Step | Who does it today | How well it is covered |
| --- | --- | --- |
| 1. Measure the pump | Gauge makers | Mature |
| 2. Predict the failure | Vendors and many papers | Crowded |
| 3. Decide what the rig does | Planners, scheduling research | Studied, mostly without predictions |
| **2 + 3 together: when should one shared rig act on an ESP warning?** | **We have found no open model** | **Our project** |

## 1. Failure prediction products
- **Baker Hughes** sells [predictive failure analytics](https://dam.bakerhughes.com/m/1a5279bc5b2ed282/original/PFA-predicts-failures-in-ESPs-saves-8-million-Europe-cs.pdf) for ESPs.
- **SLB** sells [ESP prognostic health management](https://www.slb.com/products-and-services/delivering-digital-at-scale/artificial-intelligence-solutions/innovation-factori/tailored-solutions/electrical-submersible-pump-prognostic-health-management).
- **Saudi Aramco** holds a [patent](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12612854) on predicting ESP lifespan.

We do not know what these tools do inside, so avoid claims about what they cannot do.

## 2. Prediction research
We do not train a predictor in this version. This section helps us choose realistic warning quality.

Common recipe: clean the sensor data, reduce it (often with PCA), then classify with boosted trees or neural networks. Things to watch for:
- **Leakage:** random row splits put the same pump in training and test data, which inflates accuracy.
- **Metrics:** accuracy says little when failures are rare. We need the share of failures caught, false alarms per pump-year, and how early the warning comes. Many sources count healthy pumps flagged, so convert before comparing.
- **Data:** most field data is private. ESPset is the main public set we found.

## 3. Physics models
| Approach | Good for | Use here |
| --- | --- | --- |
| Steady-state pump curve and well inflow | Daily operating point | **Yes** |
| Per-phase motor circuit | Current, power, losses | **Yes** |
| $dq$ motor model in Simulink | Start-up, harmonics, faults | No, wrong timescale |
| Dynamic well model | Control design | No, but we use its parameters |
| CFD, finite elements | Stage and motor design | No |

## 4. Rig scheduling
Mostly optimisation: which rig goes to which well, in what order, to lose the least oil. Demand is often treated as known at the start. Closest to us are Bassi et al. 2012 (offshore, uncertain durations) and Santos et al. 2023 (predicted durations). In both, the uncertainty concerns **job length**, not **when pumps will fail**. Bassi was read in full. Santos was read in part.

**What Bassi et al. 2012 already did**
- Rigs that both drill and repair wells, offshore, with waiting wells losing oil. So a rig shared between drilling and repairs is **not** new. The paper treats both as one kind of job. Its test data do not say which wells are drilled and which are repaired.
- Simulation with random job times, combined with a method that builds a schedule. Test cases have 100 wells and 1 to 10 rigs. Well locations are real, but much of the other data is artificial, because no public data was found.
- It weighs lost oil against rig rent to choose the number of rigs (five in their main case).

**What it leaves out, and we add**

| | Bassi et al. | Our model |
| --- | --- | --- |
| Jobs | All known at the start | Pumps fail one by one over 10 years |
| Uncertain | Job length | Pump life, job length, warnings |
| Warnings and false alarms | None | The main question |
| Order of work | One list, by oil rate, job time and waiting time | Tested: drilling or warned wells first |
| Rigs | 1 to 10, with travel between wells | One |

They name rescheduling with new jobs in real time as future work. Their model is better than ours at choosing routes and fleet size.

**An older simulation of ESPs and rigs.** Bassi et al. cite Accioly and Chiyoshi (1998), who simulated rigs replacing ESPs offshore to link the number of rigs to the production level. [Bassi's 2010 thesis](https://pep.ufrj.br/index.php/en/academic-information/mestrado/2010-1/408--364/file) adds that it covered fixed platforms in the Campos basin and reported waiting times and rig use. Neither description mentions warnings. So **simulating the queue of ESP wells for a rig is not new either**. What we have not found is a model that adds warnings, with false alarms, to a rig that also drills.

## 5. Offshore wind
Wind farms face the same problem: remote machines, scarce vessels and imperfect predictions. Borsotti et al. 2026 optimises predictive maintenance schedules there. Our setting adds one rig shared with drilling.

## 6. Avoiding the problem
**Backup pumps.** SLB reports that nine wells with backup ESPs in the Qatar field gained 3,564 days of production, and that 47 wells there now have two pumps. We will test backup pumps as a scenario.

## Still to check
- [x] Read Bassi 2012 in full: no failure prediction
- [ ] Find and read Accioly and Chiyoshi 1998
- [ ] Read Santos 2021 and Fernandes 2025 in full, looking for ESP failure prediction
- [ ] Search OnePetro for "ESP" with "rig schedule" and "prediction"
- [ ] Find a reliable source for offshore Gulf ESP run life, and whether these pumps wear out or fail at random
- [ ] Find published warning times for ESP failures, and read each source in full
