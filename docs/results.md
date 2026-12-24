# Results so far

*24 December 2026, second version. All inputs are uncalibrated, so read the direction and not the size of each result.* Money is in million USD over 9 measured years, compared with waiting for failure. ± is a 95% confidence interval from 100 paired runs. To rebuild everything, see `CLAUDE.md`.

**Base case:** 50 wells, one rig, 2 new wells a year, 30 days of planning before a pump job, 60% of failures caught, about 60 days of warning (30 to 90), 0.1 false alarms per pump per year. The rig serves failed wells first, then new wells, then warned wells. A warning runs out after 1.5 times its stated time.

**What changed from the first version:** it said that acting on every warning never pays at 0.2 false alarms or more. An independent check showed that this came from two rules in our code: a warned well always went ahead of drilling, and a warning never ran out. Both are now settings, and the results below replace the old ones. The reasons for the new base rules are in [`rig_rules.md`](rig_rules.md). They were written before the new runs, but after we had seen the check's 60-day numbers.

## 1. The main result: how the rig treats a warning can matter as much as how good it is

![Rig rules](../results/rig_rules.png)

Saving from acting on every warning, with about 60 days of warning:

| Failures, false alarms | Drilling first, warnings run out (base) | Drilling first, never run out | Warnings first, run out | Warnings first, never run out (first version) |
| --- | --- | --- | --- | --- |
| Wear out, 0.1 | 369 ± 18 | 339 ± 20 | 339 ± 19 | 264 ± 26 |
| Wear out, 0.2 | 332 ± 20 | 283 ± 20 | overloaded | overloaded |
| Wear out, 0.3 | 301 ± 21 | 294 ± 21 | overloaded | overloaded |
| Wear out, 0.5 | 247 ± 21 | 364 ± 23 | overloaded | overloaded |
| At random, 0.1 | 226 ± 25 | 89 ± 26 | 79 ± 41 | overloaded |
| At random, 0.2 | 114 ± 27 | −28 ± 30 | overloaded | overloaded |
| At random, 0.3 | 26 ± 30 | −17 ± 34 | overloaded | overloaded |
| At random, 0.5 | −9 ± 33 | 16 ± 32 | overloaded | overloaded |

How much the order matters depends on the false alarm rate. For wear-out failures with warnings that run out, it moves the saving by about 30 at 0.1 and by about 314 at 0.2.

- **If warnings wait behind drilling, false alarms do limited harm.** The rig answers them only when it has nothing more urgent to do.
- **If warnings go ahead of drilling, false alarms can overload the rig.** New wells then queue up, and the loss grows for as long as the simulation runs. These cases are marked "overloaded" (rig more than 95% busy), and no amount is given.
- **With drilling first, a busy rig is not a problem in itself.** The rig is also over 95% busy at 0.3 and 0.5 there, but the saving per year stays the same over 5, 9 and 18 years (`results/run_length.csv`), so we do give the amounts.

## 2. The decision map

![Decision map](../results/decision_map.png)

**Top row, the base case (drilling before warnings).** These statements hold for 30 days of planning and 2 new wells a year. With less planning or less drilling, waiting can be clearly cheaper (section 8).
- **Pumps that wear out:** acting on every warning is cheapest, or tied for cheapest, in every case up to 0.5 false alarms.
- **Pumps that fail at random:** the same up to 0.2. At 0.3, warnings of 60 days or more are tied with waiting, and so are warnings of 30 days or more at 0.5. These ties are close calls: in the independent check, one case at 0.3 came out just ahead of waiting.
- Waiting is never clearly the cheapest rule in this row.

**Bottom row (warnings before drilling):** the choice of rule matters much more here. Acting on every warning is cheapest up to 0.03. From 0.1, with 60 days of warning or more, the selective rule or waiting is usually cheapest.

**Longer warnings are not always better.** With warnings before drilling and 0.1 or more false alarms, a longer warning helps less or even hurts, because a false one stays open longer and more of them reach the rig.

**Be careful with the 10-day row.** Planning takes 30 days, but a 10-day warning runs out after 15. So a false one is always cancelled before the rig moves, and a right one only starts the planning earlier. That is why the row is about 97 everywhere.

**Planning that is cancelled costs nothing in the model, which favours acting.** The table shows what each cancelled plan could cost before acting on every warning stops paying (`results/cancelled_plans.csv`). For scale, a whole workover costs USD 3 to 5 million.

| Case | False alarms | Plans cancelled in 9 years | Break-even cost of each (million USD) |
| --- | --- | --- | --- |
| Wear out, 60 days | 0.1 / 0.3 / 0.5 | 16 / 62 / 122 | 23 / 4.9 / 2.0 |
| At random, 60 days | 0.1 / 0.2 | 19 / 45 | 12 / 2.6 |
| Wear out, 10 days | 0.1 / 0.3 / 0.5 | 41 / 122 / 204 | 2.4 / 0.8 / 0.5 |

So the base case at 0.1 is safe. The 10-day row and the columns with many false alarms are not, and should be read with this in mind.

## 3. The selective rule

The rule acts when the expected benefit of a warning is more than θ times its expected cost. θ = 0 is "act on every warning", a very large θ is "wait", and θ = 1 is the break-even rule, fixed before any run.

![Selectivity scale](../results/selectivity_scale.png)

- **In the base case, the fixed rule adds nothing.** At 0.1 false alarms and 60 days or more, it is tied with acting on every warning. At 0.3 with wear-out failures, it saves 226 ± 19 less, because it turns down most warnings.
- **It is too careful** for two reasons. It counts every false alarm as a wasted job, although many run out before the rig comes. It also treats a wrongly replaced pump as new, although a worn pump had less life left.
- **It is worth having when warnings go before drilling.** With wear-out failures and 0.2 false alarms, it saves 224 ± 20, while acting on every warning overloads the rig.
- We did not change the rule after seeing this.

## 4. False alarms: wasted pumps or lost rig time?

![False alarms or a busy rig](../results/false_alarm_or_busy_rig.png)

In the base case it is the wasted pumps. Saving at 0.3 false alarms, wear-out failures:

| | No new wells | 2 new wells a year |
| --- | --- | --- |
| Rig use when waiting | 53% | 82% |
| No false alarms at all | 386 ± 12 | 426 ± 16 |
| False alarms waste pumps but no rig time | 42 ± 19 | 240 ± 26 |
| False alarms waste rig time, but pumps are free | 472 ± 16 | 511 ± 20 |
| What happens in the model | 50 ± 17 | 301 ± 21 |

- If wasted pumps were free, false alarms would do no harm here. They would even help a little, because worn pumps get renewed.
- **False alarms do less harm on a busier rig.** More of them run out before the rig is free. This holds only because drilling goes first.
- When warnings go before drilling, much of the harm comes from lost rig time instead (section 1).

## 5. Backup pumps

![Backup pumps](../results/backup_pumps.png)

- **Backup pumps on 47 wells beat perfect warnings of 30 to 180 days, before the backup's extra price.** They save 978 ± 28. Perfect warnings save 723 ± 17 at 60 days and at most 919 ± 20 (at 120 days). With warnings before drilling, the most is 889 ± 19 (`results/perfect_warnings.csv`).
- **On 9 wells, they save less than realistic warnings do on all 50:** 261 ± 17 against 369 ± 18.
- **Warnings still help on top:** 315 ± 17 with 9 backup wells, and 186 ± 9 with 47.
- We found no published price for a backup pump. It would have to add about USD 18 million to each job on 47 wells before the backup stopped paying. If the second pump lasts only half as long, that falls to about USD 8 million. A whole workover in the Qatar case costs USD 3 to 5 million.
- This favours backup pumps: they go to the best wells first, always start, and do not age while idle.

## 6. Waiting time against the operator's three months

![Waiting time](../results/waiting_time.png)

The three months is the operator's own estimate for wells without a backup pump. It is not a measured average. The first model gave about 26 days because it left out two things:

| Added | Average wait |
| --- | --- |
| Neither | 26 days |
| 30 days of planning and parts (now the base case) | 56 days |
| New wells drilled four at a time | 61 days |
| Both | 88 days |

**This is an explanation, not a validation.** Both values are assumed. They show that ordinary causes are large enough to close the gap, not that they are the true causes. The base case still falls short of three months. Other sources also speak of months: a [vendor's cost example for subsea wells](https://www.spe-aberdeen.org/wp-content/uploads/2022/06/The-Viability-of-Rigless-ESP-for-Subsea-Applications_EuALF-2022_9_6_22_FINAL.pdf) assumes 180 days, and a [trade article](https://www.processingmagazine.com/process-control-automation/instrumentation/article/55350021/swapping-to-a-rigless-system) gives up to six months on Alaska's North Slope. Neither is a measured average.

## 7. The simple break-even formula

False alarms per pump per year at which acting on every warning stops paying:

| Failures | New wells a year | Formula | Simulation (95% interval) |
| --- | --- | --- | --- |
| Wear out | 0 | 0.17 | 0.36 (0.34–0.39) |
| Wear out | 1 | 0.21 | about 0.6 or more |
| Wear out | 2 | 0.24 | about 0.6 or more |
| At random | 0 | 0.16 | 0.15 (0.14–0.17) |
| At random | 1 | 0.20 | 0.21 (0.19–0.23) |
| At random | 2 | 0.23 | 0.39 (0.30–0.60) |

- **It works for random failures with 0 or 1 new well a year.**
- **Elsewhere it is too strict.** It accepts fewer false alarms than the simulation does. It ignores that a replaced old pump had less life left, and that false warnings can run out before a busy rig comes.
- With 2 new wells and random failures, the saving is close to zero over a wide range, so that limit is uncertain.
- In the first version, with warnings before drilling, the formula was too generous on a busy rig. The direction of its error depends on the rig's rules, and **this is the reason a simulation is needed.**

## 8. What could change the answer

One change at a time, 25 for pumps that wear out and 23 for pumps that fail at random. Full table: `results/sensitivity.csv`. Saving from acting on every warning:

| Change | Wear out, 0.1 | Wear out, 0.3 | At random, 0.1 | At random, 0.3 |
| --- | --- | --- | --- | --- |
| None (base case) | 369 ± 18 | 301 ± 21 | 226 ± 25 | 26 ± 30 |
| No planning time | 117 ± 17 | **−26 ± 19** | **−31 ± 26** | **−233 ± 28** |
| 15 days of planning | 251 ± 17 | 128 ± 21 | 101 ± 25 | **−103 ± 29** |
| 60 days of planning | 538 ± 21 | 516 ± 24 | 399 ± 27 | 252 ± 29 |
| No new wells | 275 ± 14 | 50 ± 17 | 112 ± 21 | **−234 ± 24** |
| 1 new well a year | 334 ± 17 | 181 ± 19 | 173 ± 24 | **−102 ± 27** |
| Pumps last 3 years | 437 ± 25 | 382 ± 27 | 255 ± 33 | 143 ± 31 |
| Pumps last 4 years | 315 ± 18 | 206 ± 19 | 179 ± 21 | **−44 ± 30** |
| Warnings before drilling | 339 ± 19 | overloaded | 79 ± 41 | overloaded |

Bold: acting costs more than waiting.

- **At 0.1 false alarms, acting nearly always pays.** The one exception in 48 tests is random failures with no planning time.
- **At 0.3 with random failures, there is no general answer.** Acting costs clearly more than waiting under 10 of the 23 changes. Besides those in the table, they are catching only 40% of failures, oil at USD 50, half of late oil recovered later, and pumps that last 5 years.
- **Planning time matters a lot, and it is assumed.** Much of the value of a warning is an early start to planning.
- **Pump life of 3 or 4 years** is the range published for a field offshore Abu Dhabi.
- **A Weibull shape of 1.7** gives 334 ± 22 at 0.1. This shape is our own rough estimate and not a published value. No published offshore value was found.
- **Workovers of 13 to 27 days overload the rig even without warnings** (over 99% busy when waiting), and so do 14 to 30 days, or pumps that last only 2.5 years (98%). Acting still comes out ahead, but no amounts should be quoted. The first range is the middle half of 582 offshore jobs of all types in Brazil. The wait is then about 100 days, which is not a validation.

## 9. Where a real product might sit

[Baker Hughes (SPE-214462)](https://dam.bakerhughes.com/asset/460ab485-2e32-45ae-a64b-59e518cbff75/spe-214462-ms-bkr-licensed.pdf) reports catching 56% of 54 failed pumps and clearing 90% of 200 running ones, with a 60-day tolerance. Flagging 10% of running pumps is not a yearly rate. If those pumps were watched for one to three years each (our assumption; the paper gives no period), it is roughly 0.03 to 0.1 false alarms per pump per year. With 30 days of planning, 2 new wells a year and drilling first, acting pays in all of that range. With warnings before drilling and random failures, it no longer pays at 0.1 when warnings come 90 days ahead or more.
