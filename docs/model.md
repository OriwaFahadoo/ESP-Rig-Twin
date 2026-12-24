# Field model

*This page describes the model as built. Planned changes are in [`simulation_plan.md`](simulation_plan.md).*

`simpy_model/field.py` is a discrete-event simulation of 50 wells on 6 platforms, served by one rig. Times are in days.

## Rules

- **Pump life** follows a Weibull distribution. The first pumps start part-used, so failures are spread out.
- **A failed well** produces nothing until its pump is replaced.
- **The rig** does one job at a time and never interrupts a job. Changing platform takes extra time.
- **Drilling jobs** arrive at a fixed rate and are done only when no pump job is waiting.
- **Alarms** come from a stand-in for a real predictor. A set share of failures is flagged 60 days ahead, and false alarms occur at random.
- **A planned replacement** also stops production while the rig works on the well.
- **The first year** is a warm-up and is left out of the results.

## Policies

| Name in code | Order of work |
| --- | --- |
| `reactive` | Failed wells, oldest first |
| `interval` | Failed wells, then pumps past a set age |
| `alarm` | Failed wells, then wells with an alarm |
| `opportunistic` | Any failed or flagged well on the current platform first, then as `alarm` |

Every policy faces the same pump lives and alarms for a given seed, so differences come mainly from the policy.

Planned: a **selective** rule. The main comparison will then be `reactive`, `alarm` and selective.

## Cost

Cost = oil not produced on time × oil price + number of pump replacements × replacement cost.

Two things to know:

- Oil that is deferred is counted as fully lost, which overstates the cost of downtime.
- Drilling delay is reported but **not costed**. This favours policies that keep the rig busy with planned replacements. Costing it is step 1 of the plan.

## Not modelled yet

- The cost of drilling delay, and the selective rule
- Electrical and mechanical failure clocks (steady-state physics is in `physics/`, not connected)
- Wells with a backup pump
- Spare pump lead times (not planned for this version)
- Oil production decline

## Checks

The tests compare the average wait with the Pollaczek-Khinchine formula for an M/G/1 queue, in a simplified case where it should apply (within 10%).

The model does **not** yet reproduce the published wait of about three months. With the current assumed inputs, the average wait under reactive repair is about 27 days. This gap will be reported, not tuned away.
