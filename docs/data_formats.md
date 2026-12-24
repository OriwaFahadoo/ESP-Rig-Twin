# Data formats

*What the code uses now: `params/pump_lives.csv`, written by `physics/clocks.py`, with columns `life_days`, `fail_mode` and `warning_days`. Each pump in the rig model draws one row from its own random numbers. The formats below are the first plan. They would only be needed for the optional Plant Simulation model.*

These files connect the failure clocks and the field model. Agree changes with the whole team. All times are in days.

## Pump life table (failure clocks to field model)

`scenarios/rep{r}.csv`, one row per pump.

| Column | Type | Meaning |
| --- | --- | --- |
| `well` | int | 0–49 |
| `pump_seq` | int | 0 for the first pump in the well, then 1, 2, … |
| `life_days` | float | Installation to failure |
| `start_age_days` | float | Age at time zero for `pump_seq` 0, otherwise 0 |
| `fail_mode` | text | `mechanical` or `electrical`: the clock that ran out first |
| `warning_days` | float | Longest warning the clock could give before this failure |

Write enough pumps per well to cover the full horizon.

The field model adds the warnings itself, from the share of failures caught, the false alarm rate and the warning time of each case. On the decision map the warning time is set by the case. `warning_days` is used to mark where each failure cause sits on the map.

## Results file (output of the field model)

`results/runs_{rule}.csv`, one row per case and replication. The optional Plant Simulation model writes the same columns.

| Column | Meaning |
| --- | --- |
| `rep` | Replication |
| `false_alarms_per_pump_year`, `warning_days`, `life_shape` | The case |
| `deferred_bbl` | Oil not produced on time |
| `repairs`, `preventive` | Workovers on failed and on working wells |
| `mean_wait_days` | Failure to start of workover |
| `rig_utilization` | 0–1 |
| `mean_drilling_delay_days` | Drilling job due date to start |
| `drilling_delay_cost_usd` | Cost of new wells starting late |

