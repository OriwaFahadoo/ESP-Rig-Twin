# Data formats

These files connect the physics, prediction and field models. Agree changes with the whole team. All times are in days.

## Scenario file (input to both field models)

`scenarios/rep{r}_q{level}.csv`, one row per pump.

| Column | Type | Meaning |
| --- | --- | --- |
| `well` | int | 0–49 |
| `pump_seq` | int | 0 for the first pump in the well, then 1, 2, … |
| `life_days` | float | Installation to failure |
| `start_age_days` | float | Age at time zero for `pump_seq` 0, otherwise 0 |
| `alarm_day` | float or empty | Days after installation when the alarm fires; empty if never |
| `predicted_rul_days` | float or empty | Predicted remaining life at the alarm |
| `fail_mode` | text | `wear`, `scale`, `gas`, `motor`, `cable` |

Write enough pumps per well to cover the full horizon.

## Results file (output of both field models)

`results/{model}_{policy}.csv`, one row per replication, where `model` is `simpy` or `plantsim`.

| Column | Meaning |
| --- | --- |
| `rep`, `quality` | Replication and prediction quality level |
| `deferred_bbl` | Oil not produced on time |
| `repairs`, `preventive` | Workovers on failed and on working wells |
| `mean_wait_days` | Failure to start of workover |
| `rig_utilization` | 0–1 |
| `mean_drilling_delay_days` | Drilling job due date to start |

## Sensor data (physics to prediction)

`data/sensors_rep{r}.parquet`, one row per pump per day. Not committed, because it can be rebuilt from the seed.

`well`, `pump_seq`, `day`, `intake_pressure_pa`, `discharge_pressure_pa`, `motor_temp_c`, `vibration_g`, `current_a`, `leakage_ma`, `frequency_hz`

Add noise and drift from the gauge specification in `equipment/README.md`.

> The SimPy model does not read scenario files yet. It draws pump lives itself.
