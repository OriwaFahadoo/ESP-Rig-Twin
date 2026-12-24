# How the rig treats warnings

*Written on 24 December 2026, after an independent check and before our own new runs.*

The first results let a warned well always go ahead of drilling, and kept a request open forever. An independent check showed that these two choices drove much of the answer. Both are now settings.

**What we knew when we chose:** the check had already reported savings for the 60-day case under other settings, so this choice is not blind. It was made by argument, written here before the new experiments ran, and the other setting is always reported beside it.

## The rules in the base case

1. **Certain losses come before possible ones.** Order of work: failed wells, then new wells that are already waiting, then warned wells. A failed well and a late new well are losing oil today. A warned well is still producing. (`drilling_first`)
2. **A warning runs out.** If the pump outlives the whole period in which the warning said it would fail, the request is cancelled. A later warning opens a new one. (`warning_expiry`)
3. **Warnings are not exact.** A 60-day warning means failure somewhere between 30 and 90 days later. Without this, an operator could simply wait 60 days and know for certain that a warning was false, which is not realistic. So a warning runs out after 1.5 times its stated time. (`warning_spread`)

The ±50% is assumed. We have no source for it.

## The settings we compare with

- Warned wells go ahead of drilling, as in the first version.
- Requests never run out, as in the first version.
- Exact warning times.
