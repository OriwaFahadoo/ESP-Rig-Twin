# Questions the judges may ask

Short answers to say aloud, with the evidence behind each. Numbers come from `results.md` and rest on uncalibrated inputs.

**1. Why not just use backup pumps?**
Where a well can take one, you should. In our model, backup pumps on 47 of 50 wells beat even a perfect warning system. Warnings are for the wells without a backup, and for the years before backups are installed, because a backup goes in only when the rig visits. Warnings also still helped on top of 47 backup pumps.
*Do not claim* that many wells cannot take a backup. We have no source for how many.

**2. Your model gave 27 days of waiting. The published case says three months. Why?**
The first version let the rig start planning at once and drill one well at a time. Adding 30 days of planning gives 56 days. Adding campaigns of four wells as well gives 88 days. Both values are assumed, so this explains the gap but does not validate the model. Our base case uses planning only, and we report the difference.

**3. Is it false alarms, or just a busy rig?**
Both together. We ran a test where false alarms waste a pump but use no rig time, and most of the harm disappeared. With no drilling, acting on warnings paid even at 0.3 false alarms per pump per year. With two new wells a year, it stopped paying at about 0.15.

**4. Can't your selective rule be tuned to copy the other two?**
That was a flaw in our first plan. The rule is now fixed in advance: act if the expected benefit is greater than the expected cost. Nothing is tuned, and in some cases it loses to simply waiting. We also show the whole scale from "always act" to "never act".

**5. Does it matter how early the warning is?**
Yes, up to about the usual wait for the rig. After that, more warning adds little.

**6. Your inputs are assumed. Why believe the map?**
Do not believe the exact borders. Believe the pattern: we made 16 changes, one at a time, and we say which ones move the answer. An operator can put in their own numbers. Pump life, workover time and how much pumps differ matter most.

**7. Do offshore pumps wear out, or fail at random?**
We do not know for this region, so we show both. Our failure clocks say it depends on how much pumps differ from each other.

**8. What did the motor and pump physics add?**
Two things. A worn pump hardly heats its motor, because the motor is also less loaded. And pressure and temperature gauges could warn of wear, but not of insulation ageing, so a tool that reads only those would miss most electrical failures.

**9. How do you know the code is right?**
With drilling, planning and platform moves switched off, the average wait matches the Pollaczek-Khinchine formula within 10%. With the new parts switched off, the model gives exactly its first results. The two ends of the selective scale reproduce the other two rules exactly. This tests the code, not how real the inputs are.

**10. Is it new?**
Say "we have not found an open model that joins pump warnings to a rig shared with drilling". Never say "first".

**11. What would you do next?**
Get run lives and rig logs from an operator, add current leakage as a warning sign, and make the selective rule count the pump failures likely to arrive while the rig is away.
