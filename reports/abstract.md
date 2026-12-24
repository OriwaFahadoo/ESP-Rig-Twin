# Abstract (draft, revised 24 December 2026)

**Title:** When Is a Pump Warning Worth Moving a Shared Rig? A Simulation Study of Offshore Oil Wells

**Authors:** [names, Qatar University]. A student must be first author.

Many offshore oil wells depend on an electric submersible pump, a motor and pump installed deep in the well. Replacing a failed pump usually needs a rig, and on some fields the same rig also drills new wells. In a published case from offshore Qatar, a failed well lost about three months of production waiting for the rig. Commercial tools can now warn that a pump may fail, but acting on a warning has a price. A false alarm discards a working pump and delays other wells. This study asks how reliable and how early a warning must be before a shared rig should act on it.

We develop a discrete-event simulation, which follows the field job by job, for 50 wells on six platforms served by one rig. Pump life is described by two competing failure processes: electrical, from motor heating and insulation aging, and mechanical, from pump wear. Three rules are compared: wait for failure, act on every warning, and act selectively. Delays to new wells are costed, and backup pumps are examined as a scenario. The rig queue is checked against queueing theory, and results are reported with 95% confidence intervals.

Preliminary runs with assumed inputs suggest that no single rule is best everywhere, and that the false alarm rate has the strongest influence on which rule wins. The main result will be a decision map showing when an operator should act on a warning, act selectively, or wait.

**Keywords:** discrete-event simulation, predictive maintenance, electric submersible pump, rig scheduling, decision support

---

**Before submitting**
- [ ] Add author names, emails and affiliations
- [ ] All three of us agree we can build the two failure processes, the selective rule, the cost of drilling delay and the backup-pump scenario by 5 January. None of them is in this repo yet.
- [ ] Check the length limit and format in the submission portal
- [ ] The "preliminary runs" sentence rests on a prototype outside this repo. Rebuild it here before the paper repeats it.
