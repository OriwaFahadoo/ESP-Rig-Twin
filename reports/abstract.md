# Abstract (draft)

**Title:** How Accurate Must Failure Prediction Be? A Digital Twin of an Offshore Oil Field with One Shared Rig

**Authors:** [names, Qatar University]. A student must be first author.

Electric submersible pumps lift oil from many offshore wells. When a pump fails, the well may stay shut until a rig can replace it. In a published case from offshore Qatar, a single rig served both drilling and pump replacement, and a failed well lost about three months of production. Commercial tools now predict pump failures, but acting on a prediction also has a cost: a false alarm discards a working pump and takes the rig away from other wells. How accurate a prediction must be to justify that cost remains unclear.

This study develops a digital twin of a field with six platforms, 50 wells and one shared rig. Physics-based models of pump wear and motor insulation aging generate synthetic sensor data. A machine learning model uses the data to estimate remaining useful life. A discrete-event simulation, built in Siemens Plant Simulation and cross-checked in Python, then compares four rig policies: reactive repair, fixed-interval replacement, prediction-based replacement, and prediction-based replacement that also groups jobs by platform. A designed experiment varies the share of failures predicted and the false alarm rate. Results are reported with 95% confidence intervals for deferred production, rig utilization, drilling delay and total cost.

Early runs with uncalibrated inputs suggest that frequent false alarms can remove the benefit of prediction, even when every failure is detected. The final model will be validated against queueing theory and published field data. The main outcome is a break-even accuracy curve, which operators can use to judge whether a prediction tool is good enough to act on.

**Keywords:** digital twin, discrete-event simulation, predictive maintenance, electric submersible pump, rig scheduling

---

**Before submitting**
- [ ] Add author names, emails and affiliations
- [ ] All three of us agree we can deliver everything described above
- [ ] Check the length limit and format in the submission portal
