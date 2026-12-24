# Questions the judges may ask

Short answers to say aloud, with the evidence behind each. Numbers come from `results.md` and rest on uncalibrated inputs.

**1. Why not just use backup pumps?**
Where a well can take one, you should. In our model, backup pumps on 47 of 50 wells beat even perfect warnings of 30 to 180 days, before the extra price of the backup. We found no published price, so we report the price at which it stops paying. Warnings are for the wells without a backup, and for the years before backups are installed, because a backup goes in only when the rig visits. Warnings also still helped on top of 47 backup pumps.
*Do not claim* that many wells cannot take a backup. We have no source for how many.

**2. Your first model gave 26 days of waiting. The published case says three months. Why?**
The three months is the operator's estimate for wells without a backup pump, not a measured average. Our first version let the rig start planning at once and drill one well at a time. Adding 30 days of planning gives 56 days. Adding campaigns of four wells as well gives 88 days. Both values are assumed, so this explains the gap but does not validate the model. Our base case uses planning only, and we report the difference.

**3. Is it false alarms, or just a busy rig?**
It depends on the order of work. If the rig drills before it answers warnings, the harm is the wasted pumps, not the lost rig time: if those pumps were free, false alarms would do no harm in our model. If warnings go before drilling, false alarms overload the rig, new wells queue up, and the loss keeps growing. With about 60 days of warning, that starts at about 0.2 false alarms per pump per year.

**4. Can't your selective rule be tuned to copy the other two?**
That was a flaw in our first plan. The rule is now fixed in advance: act if the expected benefit is greater than the expected cost. Nothing is tuned, and it does not always win. When drilling goes first, it adds nothing and is often too careful. It helps when warnings go before drilling. We also show the whole scale from "always act" to "never act".

**5. Does it matter how early the warning is?**
Yes. In the base case with no false alarms, going from 10 to 60 days raises the saving from 97 to 426, and from 60 to 120 days adds 119. Part of the value is simply that planning can start early, and planning takes 30 days in our model, which is assumed. If warnings go before drilling and false alarms are common, a longer warning can even hurt, because false ones stay open longer.

**6. Your inputs are assumed. Why believe the map?**
Do not believe the exact borders. Believe the pattern: we made up to 25 changes, one at a time, for both kinds of failure, and we say which ones move the answer. The largest are the order of work, planning time, the amount of drilling and workover time. An operator can put in their own numbers.

**7. Do offshore pumps wear out, or fail at random?**
We do not know for this region, and we found no published offshore value, so we show both. The average life of 3 to 4 years is published for a field offshore Abu Dhabi. Our failure clocks say that wear-out or random depends on how much pumps differ from each other.

**8. What did the motor and pump physics add?**
Two things. A worn pump hardly heats its motor, because the motor is also less loaded. And pressure and temperature gauges could warn of wear, but not of insulation ageing, so a tool that reads only those would miss most electrical failures.

**9. How do you know the code is right?**
With drilling, planning and platform moves switched off, the average wait matches the Pollaczek-Khinchine formula within 10%. With the new parts switched off, the model gives exactly its first results. The two ends of the selective scale reproduce the other two rules exactly. This tests the code, not how real the inputs are.

**10. Is it new?**
Say "we have not found an open model that joins pump warnings to a rig shared with drilling". Never say "first". Be open that each half has been done before. Bassi et al. (2012) schedule offshore rigs that both drill and repair, but all their jobs are known at the start. Accioly and Chiyoshi (1998) simulated rigs replacing pumps offshore, as described by Bassi. We add warnings and false alarms, on a rig that also drills, and we test what the rig does first. Unlike in Bassi, our pumps also fail one by one over time.

**11. What would you do next?**
Get run lives and rig logs from an operator, add current leakage as a warning sign, and make the selective rule count the pump failures likely to arrive while the rig is away.

**12. Why does the rig answer a warning that is months old, or before drilling?**
In our first version it did both, and that drove the answer. An independent check found it. Now drilling goes first, because a waiting new well is losing oil today and a warned well is still producing. A warning also runs out after 1.5 times its stated time. We show the other settings beside the base case, because this choice can matter as much as the false alarm rate.

**13. Did you choose those rules to get a better result?**
We wrote the reasons down before our new runs, in `rig_rules.md`. We had already seen the check's numbers for 60 days of warning, so the choice was not blind, and we say so. All settings are in the results.

**14. What do you leave out that favours warnings?**
Planning that is cancelled costs nothing in our model. With wear-out failures and 60 days of warning, acting stops paying if each cancelled plan costs about USD 23 million at 0.1 false alarms, but only 2 million at 0.5. Also, all late oil counts as lost. We also assume that one warning system can have any mix of false alarms and warning time.

**15. So should an operator act on every warning?**
Not always. In our base case it is cheapest or tied, but that needs drilling to go first, 30 days of planning per job and two new wells a year. If pumps fail at random and false alarms are common, less planning or less drilling makes waiting cheaper.
