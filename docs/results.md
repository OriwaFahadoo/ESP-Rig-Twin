# Results so far

*24 December 2026. All inputs are uncalibrated, so read the direction and not the size of each result.* Money is in million USD over 9 measured years, compared with waiting for failure. ± is a 95% confidence interval from 100 paired runs. To rebuild everything, see `CLAUDE.md`.

**Base case:** 50 wells, one rig, 2 new wells a year, 30 days of planning before a pump job, 60% of failures caught, 60 days of warning, 0.1 false alarms per pump per year.

## 1. The decision map

![Decision map](../results/decision_map.png)

- **Few false alarms (0.03 a year or less): act on every warning.** The one exception is a 10-day warning when pumps fail at random, which is too close to call.
- **Many false alarms (0.2 or more): never act on every warning.** The rig is then more than 95% busy.
- **In between, it depends on how pumps fail.** If they wear out, acting still pays at 0.1. If they fail at random, waiting is cheaper, because a wrongly replaced pump was as good as a new one.
- **Warning time matters up to about the usual wait for the rig, then little.** The usual wait is about 57 days here. With no false alarms, going from 10 to 60 days raises the saving from 95 to 480. Going from 60 to 120 adds only 84.

## 2. The selective rule

The rule acts when the expected benefit of a warning is more than θ times its expected cost. θ = 0 is "act on every warning", a very large θ is "wait", and θ = 1 is the break-even rule, fixed before any run.

![Selectivity scale](../results/selectivity_scale.png)

- **The fixed rule can lose, and it does.** With random failures and 0.1 false alarms, it costs 172 ± 62 more than waiting. There, θ = 2 is about as good as waiting.
- **It protects against bad warnings.** With wear-out failures and 0.2 false alarms, acting on every warning costs 520 ± 89 more than waiting, while the fixed rule saves 74 ± 27.
- **It adds little when warnings are good.** At 0.1 false alarms with wear-out failures, it beats acting on every warning by only about 5.
- **Why it loses:** it counts new wells already waiting, but not the pump failures that will arrive while the rig is busy.

## 3. False alarms, or just a busy rig?

![False alarms or a busy rig](../results/false_alarm_or_busy_rig.png)

It is the two together. False alarms do most of their damage by using rig time.

| At 0.2 false alarms, acting on every warning saves | No new wells | 2 new wells a year |
| --- | --- | --- |
| Rig use when waiting | 53% | 82% |
| No false alarms at all | 397 ± 12 | 480 ± 16 |
| False alarms waste pumps but no rig time | 179 ± 17 | 357 ± 23 |
| What happens in the model | 150 ± 16 | −520 ± 89 |

With a quiet rig, false alarms still pay their way, even at 0.3. With a busy rig, they do not. So the answer depends on **both** false alarm rate and rig load, and the paper should say so.

## 4. Backup pumps

![Backup pumps](../results/backup_pumps.png)

- **Backup pumps on 47 wells beat any warning system without them.** They save 978 ± 28. Even perfect warnings save only 791 ± 18.
- **On 9 wells, they save about as much as realistic warnings do on all 50** (261 ± 17 and 269 ± 25).
- **Warnings still help on top:** 279 ± 19 with 9 backup wells, and 192 ± 9 with 47.
- The extra price of a backup pump is left out, because we have no source for it. It would have to add about USD 18 million to each job on 47 wells before the backup stopped paying. If the second pump lasts only half as long, that falls to about USD 8 million.
- This favours backup pumps: they go to the best wells first, always start, and do not age while idle.

## 5. Waiting time against the published three months

![Waiting time](../results/waiting_time.png)

The first model gave about 26 days because it left out two things:

| Added | Average wait |
| --- | --- |
| Neither | 26 days |
| 30 days of planning and parts (now the base case) | 56 days |
| New wells drilled four at a time | 61 days |
| Both | 88 days |

**This is an explanation, not a validation.** Both values are assumed. They show that ordinary causes are large enough to close the gap, not that they are the true causes. The base case still falls short of three months. Published waits elsewhere also run to months: [180 days for a heavy intervention unit in a subsea study](https://www.spe-aberdeen.org/wp-content/uploads/2022/06/The-Viability-of-Rigless-ESP-for-Subsea-Applications_EuALF-2022_9_6_22_FINAL.pdf), and [up to six months on Alaska's North Slope](https://www.processingmagazine.com/process-control-automation/instrumentation/article/55350021/swapping-to-a-rigless-system).

## 6. The simple break-even formula

False alarms per pump per year at which acting on every warning stops paying:

| Failures | New wells a year | Formula | Simulation (95% interval) |
| --- | --- | --- | --- |
| Wear out | 0 | 0.17 | about 0.3 or more |
| Wear out | 1 | 0.21 | 0.24 (0.235–0.252) |
| Wear out | 2 | 0.24 | 0.15 (0.143–0.155) |
| At random | 0 | 0.16 | 0.14 (0.130–0.151) |
| At random | 1 | 0.20 | 0.12 (0.109–0.127) |
| At random | 2 | 0.23 | 0.08 (0.069–0.083) |

The formula is close only when the rig is quiet and pumps fail at random. With 2 new wells a year, it accepts about 1.6 to 3 times too many false alarms, because it ignores the queue. **This is the reason a simulation is needed.**

## 7. What could change the answer

Full table: `results/sensitivity.csv`. For the base case at 0.1 false alarms:

- **Waiting becomes cheaper** if pumps last 2.5 years, if workovers take twice as long, or if pumps differ twice as much from each other. The first two overload the rig even without warnings.
- **Acting stays cheaper than waiting** for oil at USD 50 or 90, 40% or 80% of failures caught, half or double the cost of a late new well, and half of late oil recovered later.
- **Leaving out the cost of drilling delay would have misled us.** At 0.2 false alarms it turns a loss of 520 into a saving of 302.

## 8. Where a real product might sit

[Baker Hughes (SPE-214462)](https://dam.bakerhughes.com/asset/460ab485-2e32-45ae-a64b-59e518cbff75/spe-214462-ms-bkr-licensed.pdf) reports catching 56% of 54 failed pumps and clearing 90% of 200 running ones, with a 60-day tolerance. Flagging 10% of running pumps is not a yearly rate. If those pumps were watched for one to three years each (our assumption; the paper gives no period), it is roughly 0.03 to 0.1 false alarms per pump per year. That is the part of the map where the answer changes, so the question is a practical one.
