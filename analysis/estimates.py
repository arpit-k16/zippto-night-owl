"""All comparisons are free delivery minus control, or first group minus second."""
from typing import NamedTuple

import numpy as np
from scipy import stats


class Estimate(NamedTuple):
    treatment: float
    control: float
    delta: float
    low: float
    high: float
    p: float


def means(t, c):
    """Welch interval and test on one observation per customer."""
    test = stats.ttest_ind(t, c, equal_var=False)
    low, high = test.confidence_interval()
    return Estimate(t.mean(), c.mean(), t.mean() - c.mean(), low, high, test.pvalue)


def conversion(t, c):
    """Two-proportion pooled z test, unpooled Wald interval in percentage points."""
    a, b = (t > 0).mean(), (c > 0).mean()
    pooled = (a * len(t) + b * len(c)) / (len(t) + len(c))
    se = np.sqrt(pooled * (1 - pooled) * (1 / len(t) + 1 / len(c)))
    width = stats.norm.ppf(.975) * np.sqrt(a * (1 - a) / len(t) + b * (1 - b) / len(c))
    p = 2 * stats.norm.sf(abs(a - b) / se)
    return Estimate(100 * a, 100 * b, 100 * (a - b), 100 * (a - b - width),
                    100 * (a - b + width), p)


def ratios(t, c, seed=20261222, draws=4000):
    """Bootstrap customers within arm. Preserve each buyer's orders as a cluster.

    Resample the number of buyers first, then buyers with replacement. This
    exactly represents a full-user resample since nonbuyers add zero to both
    parts of each ratio. Share the draws across endpoints.
    """
    rng = np.random.default_rng(seed)

    def arm(data):
        active = data[data['nights'] > 0]
        per_user = np.column_stack([active[k] for k in ('nights', 'gmv', 'allocated_cm')])
        counts = rng.binomial(len(data), len(active) / len(data), draws)
        if counts.min() == 0:
            raise ValueError("Too few buyers for this bootstrap")
        resampled = np.empty((draws, 3))
        for i, count in enumerate(counts):
            idx = rng.integers(len(active), size=count)
            resampled[i] = per_user[idx].sum(axis=0)
        return per_user.sum(axis=0), resampled

    a, x = arm(t)
    b, y = arm(c)

    def estimate(first, second, diffs):
        low, high = np.percentile(diffs, [2.5, 97.5])
        p = 2 * stats.norm.sf(abs(first - second) / diffs.std(ddof=1))
        return Estimate(first, second, first - second, low, high, p)

    return [estimate(a[k] / a[0], b[k] / b[0], x[:, k] / x[:, 0] - y[:, k] / y[:, 0])
            for k in (1, 2)]


def weekly(data):
    return np.column_stack([data[f'w{i}'] for i in range(1, 9)])


def fade(data):
    """Within-user change in weekly order rate, late four weeks minus early four."""
    weeks = weekly(data)
    return weeks[:, 4:].mean(axis=1) - weeks[:, :4].mean(axis=1)


def pvalue(p):
    return '<0.001' if p < .001 else f'{p:.3f}'


def row(label, result, digits=3):
    a, b, delta, low, high, p = result
    return (f'| {label} | {a:,.{digits}f} | {b:,.{digits}f} | {delta:+,.{digits}f} | '
            f'[{low:+,.{digits}f}, {high:+,.{digits}f}] | {pvalue(p)} |')
