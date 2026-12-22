"""Run from the repository root with python -m analysis.experiment_analysis ZIP."""
import argparse
import csv
from io import TextIOWrapper
from math import isclose
import sqlite3
from zipfile import ZipFile

import numpy as np
from scipy import stats

import analyze
from .charts import draw
from .customer_behavior import behavior
from .estimates import conversion, fade, means, pvalue, ratios, row, weekly

ROOT = analyze.ROOT


def dataset(db, archive):
    db.row_factory = sqlite3.Row
    analyze.load(db, archive)
    analyze.validate(db)
    if analyze.report(db) != (ROOT / 'ANSWERS.md').read_text(encoding='utf-8'):
        raise ValueError('Day 1 report changed. Reconcile inputs before continuing.')
    db.execute('CREATE TABLE customers(customer_id TEXT PRIMARY KEY, city TEXT, signup_date TEXT)')
    with TextIOWrapper(archive.open('customers.csv'), encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        if next(reader) != ['customer_id', 'city', 'signup_date']:
            raise ValueError('Unexpected customer schema')
        db.executemany('INSERT INTO customers VALUES (?,?,?)', reader)
    db.executescript(analyze.sql('experiment'))
    cursor = db.execute(analyze.sql('customer_behavior'))
    columns = [d[0] for d in cursor.description]
    data = np.rec.fromrecords([tuple(r) for r in cursor], names=columns)
    size, day, night, cm = db.execute("""
        SELECT (SELECT COUNT(*) FROM customers), SUM(band='Day'), SUM(band='Night'),
               (SELECT SUM(cm) FROM economics WHERE band='Night') FROM launched
    """).fetchone()
    if not (size == len(data) and set(data.arm) == {'free_delivery', 'control'}
            and db.execute('SELECT COUNT(*) FROM assignments WHERE assigned_at != date(?)',
                           (analyze.LAUNCH,)).fetchone()[0] == 0
            and data.tenure.min() >= 0 and data.after_day.sum() == day
            and data.nights.sum() == night and (weekly(data).sum(axis=1) == data.nights).all()
            and isclose(data.allocated_cm.sum(), cm, abs_tol=.005, rel_tol=0)):
        raise ValueError('Check assignments, weekly totals and store-night cost allocation')
    return data


def balance(t, c):
    split = stats.binomtest(len(t), len(t) + len(c), .5)
    cities = np.union1d(t.city, c.city)
    counts = [[(group.city == city).sum() for city in cities] for group in (t, c)]
    city_test = stats.chi2_contingency(counts)
    output = [
        '## Assignment checks', '',
        f'Free delivery includes {len(t):,} customers and control includes {len(c):,}. '
        f'The exact 50/50 split test gives p = {pvalue(split.pvalue)}. '
        f'The city mix chi-square test gives p = {pvalue(city_test.pvalue)}. '
        'All assignments date to launch. Each customer appears once.', '',
        '| Baseline measure | Free delivery | Control | Standardized difference |',
        '|---|---:|---:|---:|',
    ]
    values = [('Tenure in days', t.tenure, c.tenure),
              ('Prior day orders', t.before_day, c.before_day),
              ('Prior day GMV (₹)', t.before_gmv, c.before_gmv)]
    values += [(city + ' (%)', 100. * (t.city == city), 100. * (c.city == city))
               for city in cities]
    for label, a, b in values:
        smd = (a.mean() - b.mean()) / np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
        output.append(f'| {label} | {a.mean():,.3f} | {b.mean():,.3f} | {smd:+.3f} |')
    return output + ['', 'The measured differences are small. Balance on observed measures '
                     'cannot rule out hidden differences or interference through shared stores.']


def build(data, charts):
    t, c = data[data.arm == 'free_delivery'], data[data.arm == 'control']
    freq = means(t.nights, c.nights)
    conv = conversion(t.nights, c.nights)
    variable = means(t.variable_cm, c.variable_cm)
    allocated = means(t.allocated_cm, c.allocated_cm)
    aov, per_order = ratios(t, c)
    fees = means(t.fees, c.fees)
    weeks = [means(x, y) for x, y in zip(weekly(t).T, weekly(c).T)]
    trend = means(fade(t), fade(c))
    if charts:
        draw(ROOT / 'charts', weeks, conv, [per_order, allocated, variable, aov])

    lines = [
        '# Did free delivery pay for itself?', '',
        '**Keep the standard fee while testing a smaller, targeted offer.** '
        f'Free delivery lifted night orders per assigned user by {freq.delta / freq.control:.2%}, '
        f'but reduced contribution before store costs by ₹{abs(variable.delta):.2f} per assigned user. '
        'The conversion difference was uncertain, and the order gap narrowed over time.', '',
        'The trial ran from 28 September to 22 November 2026. All 42,000 assigned customers '
        'stay in their original groups, including those with zero purchases. '
        'Night covers 00:00 to just before 04:00 IST. Only delivered orders count.', '',
        '## Eight-week outcomes', '',
        '| Night metric | Free delivery | Control | Difference | 95% CI for difference | p |',
        '|---|---:|---:|---:|---:|---:|',
        row('Orders per assigned user', freq, 6),
        row('Conversion (%, gap in percentage points)', conv, 2),
        row('AOV (₹)', aov, 2),
        row('Fees per assigned user (₹)', fees, 2),
        row('Contribution before store costs per assigned user (₹)', variable, 2),
        row('Allocated contribution per assigned user (₹)', allocated, 2),
        row('Allocated contribution per order (₹)', per_order, 2), '',
        f'{(t.nights > 0).sum():,} free-delivery buyers placed {t.nights.sum():,} orders. '
        f'{(c.nights > 0).sum():,} control buyers placed {c.nights.sum():,}. '
        f'That is {t.nights[t.nights > 0].mean():.2f} versus {c.nights[c.nights > 0].mean():.2f} '
        'orders per buyer. This conditional comparison is descriptive because buying is a '
        'post-assignment choice.', '',
        '![Conversion by arm](../charts/conversion_comparison.png)', '',
        '### Where the money went', '',
        f'Extra merchandise margin after rider and packaging costs generated ₹{variable.delta - fees.delta:.2f} '
        f'per assigned user. Lost delivery fees cost ₹{-fees.delta:.2f} per user. '
        'We calculate the net change before rounding. '
        'Use the difference to judge the offer while the same stores remain open. '
        'Longer-term retention and capacity changes are outside this estimate.', '',
        'Allocated margin also charges ₹2,300 per enabled store-night, shared equally '
        'among its orders. All 896 nights had demand. Allocations reconcile to the '
        '[full night loss](../ANSWERS.md). The higher-volume arm absorbs more shared costs. '
        'Those estimates hold observed cost allocations fixed and should not be extrapolated '
        'to the cost of a full rollout.', '',
        '![Financial comparisons](../charts/confidence_intervals.png)', '',
        '## Did the effect last?', '',
        '![Weekly order effect](../charts/weekly_lift.png)', '',
        '| Week | Free orders/user | Control orders/user | Difference | 95% CI | p | Relative lift |',
        '|---|---:|---:|---:|---:|---:|',
    ]
    for i, w in enumerate(weeks, 1):
        lines.append(row(str(i), w, 5) + f' {w.delta / w.control:+.2%} |')
    lines += [
        '',
        f'The weekly gap changed by **{trend.delta:+.4f} orders per user** from weeks 1–4 '
        f'to weeks 5–8 (95% CI [{trend.low:+.4f}, {trend.high:+.4f}], p {pvalue(trend.p)}). '
        'This compares each user’s late weekly average with their early average, then '
        'compares those changes between arms. The decline is consistent with novelty '
        'wearing off. Eight weeks cannot identify the cause or establish lasting habits.', '',
        *balance(t, c), '', *behavior(data, t, c), '',
        '## How to read the estimates', '',
        '- Trial differences subtract control from free delivery. Lift divides the order-rate '
        'difference by the control rate. The weekly chart scales differences by 100.',
        '- Conversion means at least one night delivery. Its pooled two-proportion z test '
        'uses an unpooled 95% interval. Other customer means use Welch tests and intervals.',
        '- AOV and allocated margin per order divide group totals by group orders. '
        'Intervals use 4,000 customer bootstrap samples within arms (seed 20261222). '
        'We report percentile bounds and two-sided normal tests using bootstrap standard errors.',
        '- The main volume comparison is orders per assigned user. All p-values are '
        'two-sided and unadjusted. Treat secondary and weekly comparisons as exploratory. '
        'Shared stores and riders could make customer outcomes dependent.',
        '- [Experiment SQL](../sql/experiment.sql) · [Daytime SQL](../sql/customer_behavior.sql) '
        '· [Statistical methods](../analysis/estimates.py) · [Reproduction instructions](../README.md)',
    ]
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zipfile')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    with sqlite3.connect(':memory:') as db, ZipFile(args.zipfile) as archive:
        data = dataset(db, archive)
    result = build(data, not args.check)
    path = ROOT / 'reports' / 'experiment_results.md'
    if args.check:
        if result != path.read_text(encoding='utf-8'):
            raise SystemExit('Experiment report differs from the committed results')
        print('Day 1, experiment and daytime results match.')
    else:
        path.parent.mkdir(exist_ok=True)
        path.write_text(result, encoding='utf-8')
        print('Wrote aggregate experiment report and charts.')


if __name__ == '__main__':
    main()
