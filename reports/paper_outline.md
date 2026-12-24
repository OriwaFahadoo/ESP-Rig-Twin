# Paper outline

**Working title:** When Is a Pump Warning Worth Moving a Shared Rig? A Simulation Study of Offshore Oil Wells

| Section | Main point | Owner |
| --- | --- | --- |
| 1. Introduction | One rig drills and repairs. A warning helps only if it is reliable and early enough. | All |
| 2. Literature review | Prediction and rig scheduling are mostly studied apart. State the gap carefully, against Bassi et al. (2012) in particular. | CS |
| 3. Methods | | |
| 3.1 Mechanical clock | Operating point, wear, warning time | Mechanical |
| 3.2 Electrical clock | Circuit, temperature, insulation damage, warning time | Electrical |
| 3.3 Rig simulation | Queue, three rules, cost including drilling delay | CS |
| 3.4 Experiment | Tuning and testing on different random numbers | CS |
| 4. Data | Parameter table with sources and assumptions | All |
| 5. Results | Order of work, decision map, break-even formula, backup pumps, sensitivity | CS |
| 5.x Checks | Queueing theory, extreme cases, gap to the published wait, run life | All |
| 6. Conclusion | When to act, when to be selective, when to wait | All |

## Figures
1. System diagram
2. Decision map (main result)
3. Where electrical and mechanical failures sit on the map
4. How the order of work changes the value of a warning
5. Break-even formula against the simulation
6. How the rig spends its time under each rule

## Questions to prepare for
Short answers are in [`docs/judge_questions.md`](../docs/judge_questions.md).

- Why does the rig answer a warning that is months old, or before drilling?
- Your inputs are assumed, so why should an operator believe the map?
- The Qatar field already uses backup pumps. Why not just do that?
- Your model gives a shorter wait than the published case. Why?
- What does a day of drilling delay cost, and does it change the answer?
- Where would a real warning product sit on your map?
- Do offshore pumps wear out, or fail at random?
