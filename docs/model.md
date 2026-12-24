# Field model

*This page describes the model as built. Results are in [`results.md`](results.md).*

`simpy_model/field.py` is a discrete-event simulation of 50 wells on 6 platforms, served by one rig. Times are in days.

## Rules

- **Pump life** is read from the failure clocks ([`failure_clocks.md`](failure_clocks.md)) or drawn from a Weibull distribution. The first pumps start part-used, so failures are spread out.
- **A failed well** produces nothing until its pump is replaced.
- **The rig** does one job at a time and never interrupts a job. Changing platform takes extra time.
- **Drilling jobs** arrive at a fixed rate. They come after failed wells and before warned wells. A setting (`drilling_first`) puts warned wells first instead. Why: [`rig_rules.md`](rig_rules.md).
- **Planning time** passes between a request (a failure, or a warning that is acted on) and the earliest start of the job.
- **Backup pumps** take over when the first pump fails. The rig is needed only after both fail, and warnings count only for the second pump.
- **Alarms** come from a stand-in for a real predictor. A set share of failures is flagged a set number of days ahead, and false alarms occur at random. The real time to failure varies by ±50% around the stated warning time (assumed).
- **A warning runs out** after 1.5 times its stated time if the pump is still running. The request is cancelled, at no cost. A second warning while one is open extends it, and a warning after that opens a new one.
- **A planned replacement** also stops production while the rig works on the well.
- **The first year** is a warm-up and is left out of the results.

## Policies

| Name in code | Order of work |
| --- | --- |
| `reactive` | Failed wells, oldest first |
| `interval` | Failed wells, then pumps past a set age |
| `alarm` | Failed wells, then new wells, then wells with an alarm |
| `opportunistic` | Any failed or flagged well on the current platform first, then as `alarm` |
| `selective` | Failed wells, then new wells, then warned wells where the expected benefit is more than `selectivity` × the expected cost. Checked when the warning comes and each time the rig is free. |

The main comparison is `reactive`, `alarm` and `selective`. Every policy faces the same pump lives and alarms for a given seed, so differences come mainly from the policy.

**The selective calculation.** The chance that a warning is right is `p = rλ / (rλ + f)`.
- **Benefit** = `p` × the shorter of the usual wait and the warning time × well rate × oil price
- **Cost** = `(1 − p)` × (workover + oil lost during the job + delay to new wells already waiting) + `p` × (value of the pump life given up)

At `selectivity` 0 this is `alarm`. At a very large value it is `reactive`.

## Cost

Cost = oil not produced on time × oil price + days that new wells start late × their expected oil × oil price + number of pump replacements × replacement cost.

One thing to know:

- Oil that is deferred is counted as fully lost, which overstates the cost of downtime.

## Not modelled yet

- Ageing of a backup pump while it is idle, and failure to start
- Cable, seal and gas failures
- Oil production decline
- Cost of planning that is cancelled when a warning runs out

## Checks

The tests compare the average wait with the Pollaczek-Khinchine formula for an M/G/1 queue, in a simplified case where it should apply (within 10%).

The model does **not** reproduce the published wait of about three months. That figure is the operator's estimate for wells without a backup pump. The base case gives 56 days. See section 6 of [`results.md`](results.md) for the likely causes.
