# Research

| File | Contents |
| --- | --- |
| [`papers.md`](papers.md) | Reading list by topic, and why each paper matters to us |
| [`current_approaches.md`](current_approaches.md) | How industry and researchers handle this today, and what is missing |
| [`references.md`](references.md), `references.bib` | Reference list for the paper, checked against Crossref |
| [`run_life_and_costs.md`](run_life_and_costs.md) | Published pump life, workover time and backup-pump cost |
| `shape_estimates.py` | Our own rough Weibull shapes. Only for choosing what to test. |
| `papers/open/` | Papers whose licence allows sharing |
| `papers/local/` | Your own copies of everything else. **Ignored by git.** |
| `download.sh` | Fetches openly available papers and datasheets to your computer |

**Adding a paper**

1. Check its licence. Creative Commons goes in `papers/open/`. Anything else goes in `papers/local/`.
2. Add a row to `papers.md` saying what we use it for.
3. Add it to `references.bib`.
4. Check any number against the paper itself before using it.
