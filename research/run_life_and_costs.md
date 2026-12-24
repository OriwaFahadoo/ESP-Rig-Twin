# Published run life, repair time and backup-pump cost

*24 December 2026. For the model build. Nothing in the model has been changed.*

**How to read "Read".** *Own text* = the paper's own text was opened. *Summary of full text* = a reading tool opened the full paper and reported on it. *Abstract* = only the abstract was seen. Check a number in the paper itself before it goes into the final paper.

## 1. What this means for the inputs

| Input | Now | What the sources support |
| --- | --- | --- |
| Average pump life | 3.5 years, assumed | **Supported.** Mubarraz, offshore Abu Dhabi: "3 to 4 years" (Kuramata 2009, abstract). Test 2 to 5 years. |
| Weibull shape | 1.5 in the field file; 2.2 and about 1.2 from the failure clocks | **No published offshore value was found in anything we could open.** Test 1.0, 1.7 and 2.2, and keep both panels of the map. |
| Workover duration | 7 to 15 days, assumed | **May be short.** 582 offshore interventions in Brazil: mean 19.9 days, middle half 13 to 27 days, after outliers were removed (Santos et al. 2023). Test about 20 days, but do not make it the base case: it covers all job types. |
| Extra cost of a backup pump | 0 | **No published price found.** See section 4. |

## 2. Run life, offshore

| Field | Figure | Source | Read |
| --- | --- | --- | --- |
| **Mubarraz, Abu Dhabi** | Average 3 to 4 years; longest 4,077 days; over 320 pumps installed since 1975; 44 wells, about 10 workovers a year | [Kuramata 2009](https://doi.org/10.3720/japt.74.530) | Abstract |
| Mubarraz, earlier | Average rose from 2.1 to 3 years; longest 3,617 days | [Miwa et al. 2000](https://doi.org/10.2118/87257-ms) | Abstract |
| North Sea | 219 installations, 162 failures. The abstract gives no life or shape. | [Pastre and Fastovets 2017](https://doi.org/10.2118/187735-ms) | Abstract |
| Mediterranean, corrosive | Seven wells averaged about 300 days; a redesigned system then ran over six years | [Aklefa et al. 2023](https://doi.org/10.2118/216826-ms) | Abstract |
| Forties, North Sea | Average 500 to 650 days, longest about 8 years | [2013 ESP workshop notes](https://www.spegcs.org/media/files/files/cebfcc3a/2013-ESP-Workshop-Summary-of-Presentations.pdf) | Summary of full text. The notes warn of transcription errors. |
| Two North Sea operators, against a whole database | Mean time to failure 7.9 years, against 2.9 years | [Hart Energy](https://hartenergy.com/exclusives/well-esps-deepwater-why-not-175512) | Summary of full text. Trade press, undated. |

**Mubarraz is the best match we have:** offshore, in the Gulf, 44 wells against our 50. As a rough check, 44 wells and 10 workovers a year is one workover per well every 4.4 years, which fits a life of 3 to 4 years plus waiting.

Its limits: the abstract does not say how the average was calculated or whether it counts pumps still running. It is one field with one operator.

Industry averages point the same way: "near three years" ([Lastra 2016](https://doi.org/10.2118/182925-ms), abstract), and 27 months across 13 papers from 2000 to 2009 ([Vandevier 2010](https://www.ogj.com/drilling-production/production-operations/article/17209199/esp1-run-time-analysis-assesses-pump-performance), summary of full text).

## 3. Wear out or fail at random?

| Evidence | Shape | Weakness |
| --- | --- | --- |
| [Al-Ballam et al. 2022](https://doi.org/10.21926/jept.2204036), Kuwait, two wells | 1.54 and 0.84 (published) | Scales of 28 and 53 days, so these "failures" are not pump lives |
| [Silvia et al. 2023](https://doi.org/10.2118/214462-ms), Latin America: 19% of 243 failed pumps failed within a year and 69% before 1,000 days | **about 1.7 (our calculation)** | Failed pumps only, so life looks shorter than it is |
| Mubarraz: longest life 11.2 years among about 320 pumps averaging 3 to 4 years | **about 1.2 to 2.5 (our calculation)** | Assumes identical, independent pumps that all ran to failure. Recent pumps have not had time to run long, so this probably reads high. |
| [Mahmud and Jaluta 2025](https://doi.org/10.4314/jasem.v29i3.8), Libya, 20 runs from six wells | **1.03, 95% interval 0.72 to 1.39 (our calculation)** | Very small. One "0" entry was left out. We treated every run as a failure, but the paper does not say that each one ended in failure. |

**The three calculated values are ours. Use them only to choose which shapes to test (1.0, 1.7 and 2.2), never as model inputs or as published evidence.** The paper should say that no published offshore value was found.

*Method.* Row 2: the straight line through two points of a Weibull plot, `ln(−ln(1−F))` against `ln t`. Row 3: the shapes for which 11.2 years falls inside the middle 95% of the longest of 276 or 320 lives, for means of 3 to 4 years. Row 4: maximum likelihood, with a 95% profile likelihood interval.

## 4. Cost of a backup pump

**No source we could open gives a price.** What they do say:

| Source | What it says | Read |
| --- | --- | --- |
| [Pérez and Caicedo 2009](https://doi.org/10.2118/120889-ms), Venezuela | The starting cost is high, but net present value was always above that of a single pump, with less chance of a loss | Abstract |
| [Gann et al. 2007](https://www.offshore-mag.com/subsea/article/16760940/dual-esp-completions-solve-west-africa-deferred-production), offshore Gabon | The added cost was "valuable insurance". No figure. | Summary of full text |
| [SLB Qatar case](https://www.slb.com/resource-library/case-study-with-navigation/al/dual-esp-nine-wells-qatar-cs) | Benefits only, no extra cost | Summary of full text |
| [Ersetig et al. 2025](https://doi.org/10.2118/228947-ms), offshore Mexico | The field moved to dual pumps only. No cost in the abstract. | Abstract |

For scale only: [RISC's 2021 report on the Buffalo field](https://riscadvisory.com/wp-content/uploads/2021/04/RISC-CPR-Buffalo-23Mar2021b.pdf), offshore, budgets about USD 0.8 million for a whole pump replacement with a hydraulic workover unit, plus an allowance for the unit, and assumes a 3-year pump life (p. 37; summary of full text). This is a forecast, not a measured cost.

**Suggested wording:** "No published price was found, so the break-even extra cost is reported instead." The model's break-even of about USD 18 million per job (USD 8 million if the second pump lasts half as long) can then be compared with the USD 3 to 5 million of a whole workover in the Qatar case. Do not enter a price as if it were sourced.

## 5. Other figures found on the way

- **Workover duration.** [Santos et al. 2023](https://doi.org/10.1016/j.compchemeng.2022.108088), Table 7, own text: 582 records, mean 19.9 days, SD 9.2, quartiles 13, 20 and 27, range 1 to 40. **The authors removed outliers first (their section 3), so very long jobs are missing.** Pump replacement ("Substituição de BCS") is the most common job description, but the table covers all interventions, and about half used floating rigs. A jack-up or platform rig may be faster.
- **Rig day rates.** Same paper, introduction, own text: USD 50,000 to 700,000. The Qatar figure of 120,000 is inside this range.
- **Waiting for a rig.** Six months to a year, offshore West Africa in 2007 (Gann et al.). Our three months is not extreme.
- **Repeat failures.** [VAALCO's 2017 annual filing](https://www.sec.gov/Archives/edgar/data/894627/000089462718000013/egy-20171231x10k.htm), Gabon (summary of part of the text): one well's pump failed again within about two months of its workover, while wells on three other platforms ran up to four years. This supports large differences between pumps.
- **Warning quality.** [Abdalla et al. 2022](https://doi.org/10.1021/acsomega.1c05881), summary of full text: 0.60 recall and 0.80 precision, but only up to 7 days ahead. That is much shorter than our 60 days. These are shares of data points, not alarms per pump per year.

## 6. What could not be opened

**Free, but closed to automated reading. Open it in a browser:**
1. [Kuramata 2009, full PDF](https://www.jstage.jst.go.jp/article/japt/74/6/74_6_530/_pdf), in Japanese. **Most useful of all:** it may show how the 3 to 4 years was calculated, failures by cause, and lives by period.

**Need the QU Library (OnePetro, ScienceDirect):**

2. [Pastre and Fastovets 2017](https://doi.org/10.2118/187735-ms), SPE-187735: offshore survival curves.
3. [Miwa et al. 2000](https://doi.org/10.2118/87257-ms), SPE-87257: Mubarraz lives and failure causes.
4. [Pérez and Caicedo 2009](https://doi.org/10.2118/120889-ms), SPE-120889: the best chance of a backup-pump price.
5. [Malone et al. 2017](https://doi.org/10.2118/185156-ms), SPE-185156: simulated pump economics, including offshore West Africa and Asia.
6. [Bailey et al. 2006](https://doi.org/10.2118/96722-pa), SPE-96722: the standard method for pumps still running.
7. [Bassi et al. 2012](https://doi.org/10.1016/j.cie.2012.08.001): the closest rig-scheduling study to ours. **Done:** read in full on 24 December. See `current_approaches.md`.
