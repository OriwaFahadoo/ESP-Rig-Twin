# Simulation plan

*Written 24 December 2026. Steps 1 to 4, 6 and 7 were built the same evening; see [`results.md`](results.md). The rig-free scenario was not built. This page is kept as the plan it was. The main change: the selective rule no longer has tuned cutoffs K and Q. It is now one scale fixed in advance (see [`model.md`](model.md)), because tuned cutoffs could copy the other two rules.*

## What the simulation must answer

When one rig must both drill wells and replace failed pumps, **how reliable and how early must a warning be before the rig should act on it?**

**Main chart, the decision map:**
- Across: false alarms per pump per year
- Up: warning time in days
- Colour: the rule with the lowest cost (wait, act on every warning, act selectively), or "too close to call"
- Two panels: pumps that wear out, and pumps that fail at random

## The three rules

| Rule | What the rig does | In the code today |
| --- | --- | --- |
| Wait | Replaces failed pumps only | Built: `reactive` |
| Act on every warning | Failed wells first, then every well with a warning, then drilling | Built: `alarm` |
| Act selectively | Failed wells first. A warned well is served only if few drilling jobs are waiting and the well produces enough oil | **Not in the repo** |

The selective rule has two cutoffs: the most drilling jobs allowed to be waiting (K), and the smallest well rate worth a visit (Q). Both must be tuned for each case, or the comparison is unfair.

`interval` and `opportunistic` stay in the code but are not part of the main comparison.

## How the parts connect

```
electrical clock (motor heat, insulation) ─┐
                                           ├─> pump life, cause, warning time ─> rig model ─> cost ─> decision map
mechanical clock (pump wear) ──────────────┘
```

A **failure clock** is a small model that says when one cause would end a pump's life. The pump fails when the first of its two clocks runs out.

## Build steps, in order

Each step ends with something that can be checked. Do not start the experiments before step 5 is done.

### 1. Cost the drilling delay
- Add a cost for each day a new well starts late, including wells still waiting when the run ends.
- First value: 2,000 bbl/day × USD 70, **assumed**.
- **Watch for:** if the rig is always busy, the drilling queue grows for the whole run and the cost depends on how long we simulate. Report rig use for every case, and mark cases above 95% as "rig overloaded".
- **Done when:** setting the cost to zero gives exactly the old results.

### 2. Add the selective rule
- Add K and Q as settings.
- **Done when:** with K very large and Q = 0 it gives exactly the same result as `alarm`.

### 3. Build the two failure clocks
**Mechanical**
- Head loss `w` grows with time at a rate that differs between pumps. The pump fails when `w` reaches a limit.
- Uses `physics/well.py`. Resize the example well to 1,000–3,000 bbl/day of oil first.

**Electrical**
- Motor load gives losses, and losses and fluid flow give winding temperature.
- Insulation life roughly halves for every 10 °C hotter. Damage adds up until the insulation fails.
- Uses `physics/motor.py`, with a two-pole motor that suits the well.

**The link:** a worn pump moves less fluid, so its motor cools less and ages faster.

**Warning time:** the days between a clock's sign becoming larger than the gauge error in `equipment/README.md` and the failure. For wear the sign is pressure rise across the pump. For the motor it is winding temperature or leakage current. This gives a plausible range, not a measured one.

**Output:** a table of pump lives with cause and warning time. The rig model only reads it.

**Done when:**
- With one clock switched off, all failures come from the other.
- Every case has the same average pump life, so cases differ in *how* pumps fail and not in how often.
- The table gives a warning time and a rate of rising risk that can be marked on the decision map.

**Fallback:** if the clocks are not working by 30 December, use a published life curve. **Check on 2 January:** if neither clock moves the answer, say so in the paper.

### 4. Add the scenarios
- **Backup pumps:** a second pump starts when the first fails, and the rig is needed only after both fail. Run 0, 9 and 47 wells.
- **Rig-free replacement:** some pumps are replaced without the rig. Do this only if time allows.

### 5. Verify, then freeze on 5 January
See "Checks" below. After the freeze, only bug fixes.

### 6. Run the experiments
See the next section.

### 7. Derive a simple break-even formula
- A warning is right with probability `p = r·λ / (r·λ + f)`, where `r` is the share of failures caught, `λ` is failures per pump per year and `f` is false alarms per pump per year.
- Acting pays when `p` × (lost production avoided) is greater than `(1 − p)` × (cost of replacing a working pump, including the rig time).
- Compare the formula with the simulated map and explain where they differ. The formula ignores the queue, so they should differ most when the rig is busy.

With our assumed life of 3.5 years and 60% of failures caught:

| False alarms per pump per year | Share of warnings that are right |
| --- | --- |
| 0.03 | 85% |
| 0.1 | 63% |
| 0.2 | 46% |
| 0.3 | 36% |

## Experiments

| | Values |
| --- | --- |
| False alarms per pump per year | 0, 0.03, 0.1, 0.2, 0.3 |
| Warning time, days | 10, 30, 60, 90, 120 |
| How pumps fail | Wear out, at random |
| Rules | Wait, act on every warning, selective |
| Share of failures caught | 60% (assumed) |

That is **50 cases** on the map.

**Tune, then test**
1. For each case, try K = 0, 1, 2 and Q = 0, 1,500, 2,000, 2,500 bbl/day on 50 tuning runs. Keep the best pair.
2. Compare the three rules on 100 **different** runs.
3. Use the same pumps for every rule, and give a 95% confidence interval on the difference in cost.
4. If the interval between the best two rules includes zero, mark the case "too close to call".

This is about 40,000 runs. The current model takes about 0.03 seconds a run (570 runs in about 15 seconds), so expect roughly 20 minutes on one processor core. The failure clocks and new rules may slow it.

**Sensitivity, one change at a time on a few cases near the borders of the map**
- Share of failures caught: 40% and 80%
- Cost of a late new well: half and double
- Wells drilled back to back: 1 and 4
- Backup pumps: 0, 9 and 47 wells
- Oil price, and how long a workover takes

**A caution for the paper:** a real warning system has one sensitivity setting. Catching more failures usually means more false alarms, so not every point on the map can be reached by one product.

## Checks

| Check | What it shows | State |
| --- | --- | --- |
| Rig wait against the queueing formula, in a simplified case | The code queues correctly. It says nothing about reality. | Built, within 10% |
| Same seed gives the same result | Repeatable | Built |
| No warnings: `alarm` equals `reactive` | Rules are consistent | Built |
| No failures, no drilling, useless warnings | Extremes behave sensibly | Built |
| Rig wait against the published 3 months | Closeness to the real case | **Gap: the first model gave about 26 days** |
| Pump life against published data | Closeness to real pumps | The average is fitted to 3 to 4 years, published for a field offshore Abu Dhabi. No independent check yet. |

Do not tune the model until it gives 90 days and then call that validation. Report the gap, and say which missing causes could explain it: long drilling campaigns, waiting for parts, permits.

## Dates

| Date | Result |
| --- | --- |
| 27 Dec | Steps 1 and 2 done and tested |
| 30 Dec | Both failure clocks give a life table, or we use the fallback |
| 2 Jan | Clocks connected to the rig model. Decide whether they change the answer. |
| 4 Jan | Backup pumps and extreme-case checks |
| **5 Jan** | **Model frozen** |
| 6–9 Jan | Decision map, sensitivity, break-even formula |
| 10–13 Jan | Write and review the paper |
| **14 Jan** | **Submit, one day early** |

## If time runs short

Cut in this order: Plant Simulation, rig-free replacement, the winding-temperature link between the clocks, extra sensitivity runs.

**Keep:** the cost of drilling delay, the tuned selective rule, two failure causes (even if from published curves), the backup-pump scenario, and the checks.

## Not in this version

- **Machine learning.** Warnings are described by their quality: failures caught, false alarms, warning time.
- **Slowing a pump after a warning.** It did not help in early tests.
- **Several rigs, or a named real field.** We study one hypothetical field.
- **Plant Simulation** is optional, after the freeze. See `plantsim.md`.
