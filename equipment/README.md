# Equipment

What each part does, the numbers we need, and where to find the real documentation. The equations are in [`docs/physics/esp_physics.pdf`](../docs/physics/esp_physics.pdf).

**Datasheets are not stored on GitHub**, because they belong to the manufacturers. Run `bash research/download.sh` to save them in `equipment/datasheets/` on your computer.

## At a glance

| Part | Job | How it fails | Physics section |
| --- | --- | --- | --- |
| Pump | Adds pressure, stage by stage | Sand wear, scale, gas lock | 3 |
| Intake, gas separator | Lets fluid in, keeps free gas out | Plugging | – |
| Seal (protector) | Keeps well fluid out of the motor, carries thrust | Leaks, thrust bearing wear | 1 |
| Motor | Turns the shaft | Winding insulation, bearings | 4, 6 |
| Motor lead extension | Flat cable past the pump to the motor | Damage, heat, voltage peaks | 5 |
| Power cable, penetrators | Carry power down the well | Insulation breakdown | 5 |
| Downhole gauge | Measures pressure, temperature, vibration, leakage | Loss of signal | 7 |
| Drive, filter, transformer | Set speed and voltage | Voltage peaks that harm the cable and motor | 5 |
| Rig | Pulls and replaces the pump string | One rig, many jobs | 9 |

## Pump
Each stage is a spinning impeller and a fixed diffuser. The published curve is for **one stage in water at 60 Hz**: multiply head by the number of stages, then correct for speed.

- **Curve in use:** a published well and pump model, coefficients in `physics/well.py`
- **Real curves:** [PumpCurveDigitizer](https://github.com/Accutant/PumpCurveDigitizer) has fitted curves for SLB REDA and Baker Hughes pumps: head in ft, power in hp and efficiency in %, per stage, against bbl/d. The page states **no licence**, so ask the author before copying the data here.
- **Range:** stay inside the maker's recommended flow range. Outside it, thrust wears the stages faster.

## Motor

| Example: SLB REDA Maximus | 375 series | 456 series | 562 series |
| --- | --- | --- | --- |
| Outside diameter | 3.75 in | 4.56 in | 5.62 in |
| Power, single section, 60 Hz | 14.3–71.4 hp | 30–270 hp | 37.5–563 hp |
| Power, tandem, 60 Hz | up to 285.6 hp | up to 540 hp | up to 1,126 hp |
| Frequency | 30–90 Hz | 30–90 Hz | 30–90 Hz |
| Maximum winding temperature | 177–204 °C | 177–204 °C | 177–204 °C |

Two-pole, three-phase, squirrel-cage and oil-filled. [Datasheet](https://www.slb.com/-/media/files/al/product-sheet/reda-maximus-bolt-on-motors-ps.ashx)

**Published parameters for modelling**

| Motor | What is given | Source |
| --- | --- | --- |
| 900 hp, 4385 V, 124 A, 60 Hz, four-pole | Full equivalent circuit. Used in `physics/motor.py`. | [Lingom et al.](https://www.osti.gov/servlets/purl/1847523) |
| 130 hp, 2345 V, 50 Hz, two-pole, 2845 rpm | Geometry and ratings. A better size for us. | [Rezaee-Alam 2022](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/elp2.12223) |
| 70 kW, 1190 V, 2910 rpm, efficiency 0.845, power factor 0.84 | Bench tests with stator and rotor values. **The best candidate for our wells.** | [Bench test study](https://www.researchgate.net/publication/341677346_Performance_characteristics'_study_of_a_submersible_electric_motor_based_on_the_bench_tests_results) |

## Cable
Common sizes are No. 1, 2, 4 and 6 AWG, round or flat, armoured. A usual limit is 30 V of drop per 1,000 ft.

| Solid copper size | Resistance at 20 °C |
| --- | --- |
| No. 1 AWG | 0.124 Ω per 1,000 ft |
| No. 2 AWG | 0.156 Ω per 1,000 ft |
| No. 4 AWG | 0.248 Ω per 1,000 ft |

[Kerite brochure](https://marmoniei.com/wp-content/uploads/2025/02/Kerite-Pump-Cable-Brochure-12.23.pdf). It labels these "per 100 ft", which looks like a misprint: standard copper values are per 1,000 ft.

## Downhole gauge
**Use these numbers to judge how early a sign of failure can be seen.** Example: SLB Phoenix xt150. [Datasheet](https://www.slb.com/-/media/files/al/product-sheet/phoenix-xt150-ps.ashx)

| Measurement | Range | Accuracy | Resolution | Drift |
| --- | --- | --- | --- | --- |
| Intake and discharge pressure | 0–5,800 psi | ±5 psi | 0.1 psi | 15 psi per year |
| Intake temperature | 0–150 °C | ±2 °C | 0.1 °C | – |
| Motor temperature | 0–340 °C | ±4 °C | 0.1 °C | – |
| Vibration | 0–30 g | ±0.5 g | 0.1 g | – |
| Current leakage | 0–30 mA | ±0.05 mA | 0.001 mA | – |

Pressure drift matters: over three years it could reach 45 psi and look like slow wear.

Another example: [Alkhorayef SPECTRUM](https://alkhorayefpetroleum.com/wp-content/uploads/2025/03/SPECTRUM-Downhole-Monitoring-System.pdf), which lists what each signal is used to diagnose.

## Drive and transformer
The drive changes frequency to control pump speed. Low-voltage drives need a step-up transformer. Medium-voltage drives do not.

- [Baker Hughes Electrospeed Advantage](https://dam.bakerhughes.com/m/421023c7706907a0/original/electrospeed-advantage-indoor-vsd-slsh.pdf) (low voltage)
- [SpeedStar MVD](https://www.sensiaglobal.com/getmedia/b2625578-10eb-460b-9e7f-6651ce825c4c/Speedstar-MVD-Nema-3-15-AL-43886-PS.pdf) (medium voltage, open in a browser)

## Full catalogues
The large vendor catalogues are not openly hosted by every maker. Request them instead of using copies from document-sharing sites.

- [SLB REDA motors and catalogue](https://www.slb.com/products-and-services/innovating-in-oil-and-gas/completions/artificial-lift/electrical-submersible-pumps/reda-esp-pump-system/motors)
- [Halliburton ESP systems](https://www.halliburton.com/en/production/artificial-lift/electric-submsersible-pumping-systems) ("Request Product Catalog")
- [ESP list by maker and series](https://wiki.pengtools.com/index.php?title=ESP_catalog), including Novomet and Borets

## Standards
Paid documents; Qatar University Library may have access.

| Standard | Covers |
| --- | --- |
| API RP 11S | Operation, maintenance and troubleshooting |
| API RP 11S1 | Teardown reports. **Useful for naming failure modes.** |
| API RP 11S2 | Pump testing |
| API RP 11S3 | Installation |
| API RP 11S4 | Sizing and selection |
| API RP 11S5, 11S6 | Cable application and testing |
| API RP 11S7 | Seal sections |

[Overview of the standards](https://production-technology.org/updated-list-api-iso-standards-esp/)
