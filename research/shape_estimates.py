"""Rough Weibull shapes implied by published run-life figures (run_life_and_costs.md, section 3).
Run: python shape_estimates.py   (needs numpy and scipy)"""
from math import exp, gamma, log
import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2, weibull_min

# Silvia et al. 2023: 19% of failed pumps within a year, 69% before 1,000 days
f1, t1, f2, t2 = 0.19, 365.25, 0.69, 1000
shape = (log(-log(1 - f2)) - log(-log(1 - f1))) / log(t2 / t1)
print(f"Silvia et al. 2023: shape {shape:.2f}")

# Kuramata 2009: longest of N lives is 4,077 days, mean 3 to 4 years
def p_longest_below(b, mean_years, n, longest=4077):
    scale = mean_years * 365.25 / gamma(1 + 1 / b)
    return exp(n * log(1 - exp(-((longest / scale) ** b))))

for n in (276, 320):          # 320 installed; 276 leaves out 44 still in wells
    for mean in (3, 3.5, 4):
        s = [brentq(lambda b: p_longest_below(b, mean, n) - p, 0.4, 6) for p in (0.025, 0.5, 0.975)]
        print(f"Mubarraz, N={n}, mean {mean} years: shape {s[0]:.2f} / {s[1]:.2f} / {s[2]:.2f}")

# Mahmud and Jaluta 2025, Table 4, zero entry left out
x = np.array([1804, 472, 171, 589, 282, 165, 961, 1688, 619, 4294, 129, 782, 1398, 355, 419, 1812, 228, 820, 119, 253])
fit = weibull_min.fit(x, floc=0)[0]

def log_lik(k):               # scale set to its best value for this shape
    return weibull_min.logpdf(x, k, scale=np.mean(x ** k) ** (1 / k)).sum()

cut = log_lik(fit) - chi2.ppf(0.95, 1) / 2
low, high = brentq(lambda k: log_lik(k) - cut, 0.2, fit), brentq(lambda k: log_lik(k) - cut, fit, 4)
print(f"Libya: shape {fit:.2f}, 95% {low:.2f} to {high:.2f}")
