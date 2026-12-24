"""Sensitivity analysis with an unchanged store footprint and order mix."""
from math import ceil


def economics(frame, volume=0, basket=0, fee=0, rider=0, store=0):
    """Volume and fixed cost changes in percent. Other changes in rupees per order."""
    n = int(frame.orders.sum())
    fixed = frame.fixed.sum()
    unit = (frame.cm.sum() + fixed) / n + .22 * basket + fee - rider
    projected = round(n * (1 + volume / 100))
    fixed *= 1 + store / 100
    threshold = ceil(fixed / unit) if unit > 0 else None
    return {"orders": projected, "unit": unit, "fixed": fixed, "cm": unit * projected - fixed,
            "threshold": threshold, "gap": max(0, threshold - projected) if threshold is not None else None}
