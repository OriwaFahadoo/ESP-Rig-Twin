# Plant Simulation model: build plan

**Optional.** Not started. Begin only after the SimPy model is frozen on 5 January, and only if the paper is on track. Follow the rules in `docs/model.md` exactly, so the two models can be compared.

**Software:** [Tecnomatix Plant Simulation, student](https://resources.sw.siemens.com/en-US/download-tecnomatix-plant-simulation-student-software). Free, Windows only, up to 80 objects. Check in the software what counts as an object.

## Objects

| Object | Count | Purpose |
| --- | --- | --- |
| EventController | 1 | 10-year run |
| Station | 6 | One per platform |
| Rig (a movable object) | 1 | Moves between platforms |
| Tables | about 5 | Wells, scenario, drilling queue, results, settings |
| Methods | about 8 | Logic below |

Keep wells as **table rows**, not objects.

## Methods

1. `init`: load the pump life table, install first pumps, schedule failures and alarms
2. `onFailure`: mark the well as down
3. `onAlarm`: flag the well
4. `onDrillingDue`: add a drilling job
5. `chooseJob`: apply the policy (same order as `next_well` in `field.py`)
6. `moveRig`: wait for the move time if the platform changes
7. `finishWorkover`: install the next pump and restart production
8. `endSim`: write the results file

## Checks before trusting it

- [ ] Drilling and moves off, random failures: the wait matches the queueing formula
- [ ] Same pump life table as SimPy with fixed job durations: identical failure and workover counts
- [ ] All random durations on: results agree within confidence intervals
