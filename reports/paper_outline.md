# Paper outline

| Section | Main point | Owner |
| --- | --- | --- |
| 1. Introduction | Failed wells wait for one rig. Predictions exist, but their value depends on the decision. | All |
| 2. Literature review | Prediction and rig scheduling are studied apart. State the gap carefully. | CS |
| 3. Methods | | |
| 3.1 Pump and wear | Operating point, degradation | Mechanical |
| 3.2 Motor and insulation | Circuit, temperature, aging | Electrical |
| 3.3 Prediction | Features, split by well, baseline | CS |
| 3.4 Field simulation | Rules and policies | Plant Simulation lead |
| 4. Data | Parameter table with sources and assumptions | All |
| 5. Results | Break-even curve, policy comparison, rig time | CS |
| 5.x Validation | Queueing theory, published wait, run life, two models compared | All |
| 6. Conclusion | What accuracy is needed, and when backup pumps are the better choice | All |

## Figures
1. System diagram
2. Break-even curve (main result)
3. Cost by policy
4. How the rig spends its time
5. SimPy against Plant Simulation

## Questions to prepare for
- Your data is synthetic, so why should an operator believe it?
- The Qatar field already uses backup pumps. Why not just do that?
- What does drilling delay cost, and does it change the answer?
- Which assumption matters most?
