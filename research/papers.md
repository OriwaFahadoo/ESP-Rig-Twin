# Reading list

**Read** shows how far we have checked each one: *Text* means we took values or statements from the paper itself, *Abstract* means only the summary has been read. Read a paper properly before citing it.

**Start here:** the four papers marked ★.

## ESP failures and run life

| Paper | Why it matters | Read | File |
| --- | --- | --- | --- |
| [Al-Ballam et al. 2022](https://www.lidsen.com/journals/jept/jept-04-04-036), Kuwait field data ★ | Open Weibull analysis of Gulf ESP failures: 61% electrical. **Caution:** it reports 971 failures from 10 wells in five years and mean times between failures of 11–354 days, so its "failures" probably include trips and restarts. Do not use as pump life without checking. | Text | Link |
| [Fakher et al. 2021](https://link.springer.com/content/pdf/10.1007/s13202-021-01271-6.pdf) | Review of ESP failure mechanisms | Abstract | Link |
| [Alsadah, SPE-173703](https://www.scribd.com/document/366511557/alsadah2014) | Saudi field data: motor lead extensions, motors and penetrators dominate | Abstract | Library |
| [Weibull study, Sudan, 2018](https://ui.adsabs.harvard.edu/abs/2018meal.conf92468B/abstract) | Method for fitting ESP run life | Abstract | Library |
| [SPE-223341, 2024](https://onepetro.org/spemoce/proceedings-abstract/24MOCE/24MOCE/575361) | Weibull fitting for ESPs in Python | Abstract | Library |
| [Lea, Factors affecting ESP run life](https://www.swpshortcourse.org/sites/default/files/papers/27.pdf) | Practical checklist, and how to define a "failure" | Text | Local |

## Failure prediction

| Paper | Why it matters | Read | File |
| --- | --- | --- | --- |
| [Varejão et al. 2024, ESPset](https://doi.org/10.1016/j.knosys.2024.111452) ★ | **Real, public** ESP vibration data: 6,032 tests on offshore pumps. [Data and code](https://github.com/NINFA-UFES/ESPset), MIT licence. These are single tests, not records up to failure, so they suit fault diagnosis and not remaining life. | Text (data guide) | Link |
| [Damarla and Zhu 2026](https://arxiv.org/abs/2609.22360) | Uses ESPset and tests on pumps never seen in training, as we should | Abstract | Open |
| [Abdalla et al. 2022, ACS Omega](https://pubs.acs.org/doi/10.1021/acsomega.1c05881) | PCA with XGBoost on ESP sensor data, with attention to false alarms | Abstract | Link |
| [Physics-informed transformer](https://pmc.ncbi.nlm.nih.gov/articles/PMC13572462/) | Predicts both failure and remaining life. Free full text. | Abstract | Link |
| [CatBoost study 2025](https://link.springer.com/article/10.1007/s13202-025-02070-z) | Recent field-data method | Abstract | Link |
| [AUC thesis](https://fount.aucegypt.edu/cgi/viewcontent.cgi?article=3662&context=etds) | ESP run-life prediction, with a long literature review | Abstract | Link |

## Rig scheduling

| Paper | Why it matters | Read | File |
| --- | --- | --- | --- |
| [Santos et al. 2021](https://gamma-opt.aalto.fi/publication/santos-2021/) ★ | Review of the rig scheduling literature | Abstract | Link |
| [Santos et al. 2023](https://doi.org/10.1016/j.compchemeng.2022.108088) | Predicts workover duration, then schedules rigs. Its summary table covers earlier work. | Text (parts) | Open |
| [Bassi et al. 2012](https://doi.org/10.1016/j.cie.2012.08.001) ★ | **Closest older rig study.** An offshore fleet that drills and repairs, with uncertain job times. All jobs are known at the start. No failures over time and no warnings. See `current_approaches.md`. | Text (all) | Local |
| Accioly and Chiyoshi 1998 | Simulation of rigs that replace ESPs on fixed offshore platforms. **An older simulation of the pump and rig queue.** We have only read about it in Bassi's two texts. | Not found yet | None |
| [Offshore rig scheduling simulation](https://www.researchgate.net/publication/370894098_Offshore_Oil_Rig_Scheduling_Simulation_a_multi-perspective_approach) | Monte Carlo simulation of offshore rigs | Abstract | Link |
| [Fernandes et al. 2025](https://doi.org/10.1109/ISCMI67495.2025.11358459) | Rig scheduling with uncertainty. Check how close it is to our work. | Title | Library |
| [Workover fleet sizing 2018](https://pubs.acs.org/doi/10.1021/acs.iecr.7b04500) | Deterministic and stochastic models | Abstract | Link |

## From prediction to decision (other industries)

| Paper | Why it matters | Read | File |
| --- | --- | --- | --- |
| [Borsotti et al. 2026](https://doi.org/10.1016/j.oceaneng.2026.125424) ★ | Predictive maintenance scheduling for offshore wind. The nearest match to our idea outside oil and gas. | Abstract | Open |
| [Alam 2026, Vaasa](https://osuva.uwasa.fi/bitstreams/04bbd814-4384-42a1-aa1f-3e722d36c9e2/download) | From prediction to prescription for offshore wind | Abstract | Link |

## Pump, motor and cable models

| Paper | Why it matters | Read | File |
| --- | --- | --- | --- |
| [Lingom et al.](https://www.osti.gov/servlets/purl/1847523) | Complete ESP electrical system with motor and cable values. Used in `physics/motor.py`. | Text | Local |
| [Physics-informed echo state networks](https://arxiv.org/abs/2409.19140) | Appendix B has a full ESP well model. Used in `physics/well.py`. | Text | Local |
| [Carvalho et al. 2024](https://arxiv.org/abs/2310.03001) | Estimates pump parameters from intake and discharge pressure. Relevant to detecting wear. | Abstract | Open |
| [Vivek et al. 2002](https://www.iitk.ac.in/npsc/Papers/NPSC2002/131.pdf) | Short, clear Simulink model of a motor and submersible pump | Abstract | Local |
| [Rezaee-Alam 2022](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/elp2.12223), [2023](https://ietresearch.onlinelibrary.wiley.com/doi/full/10.1049/elp2.12305) | Two-pole ESP motor with published dimensions | Abstract | Link |
| [ESP system model 2018](https://www.sciencedirect.com/science/article/pii/S0920410518310519) | Generation, cable, motor and pump together | Abstract | Library |
| [Sensorless control of ESP motors](https://arxiv.org/abs/2503.22855) | Permanent-magnet motors, the main alternative | Abstract | Local |
| [Amao, ESP course slides](https://faculty.ksu.edu.sa/sites/default/files/4-electricalsubmersiblepumps.pdf) | Best starting point for a teammate new to ESPs | Text (parts) | Local |

## Control

| Paper | Why it matters | Read | File |
| --- | --- | --- | --- |
| [Costa et al. 2026](https://arxiv.org/abs/2611.39568) | Field-tested ESP controller with Petrobras co-authors: 6.2% more oil in the final test | Abstract | Open |
| [Rebello et al. 2025](https://psecommunity.org/wp-content/plugins/wpor/includes/file/2506/LAPSE-2025.0336-1v1.pdf) | Keeps ESPs inside their operating limits | Abstract | Open |
