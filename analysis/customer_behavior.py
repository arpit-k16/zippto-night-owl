"""Contrast descriptive adoption cohorts with the randomized offer comparison."""
from .estimates import means, row


def behavior(data, t, c):
    buyers, others = data[data['nights'] > 0], data[data['nights'] == 0]

    def change(group):
        return group['after_day'] - group['before_day']

    return [
        '## Do night customers order more during the day?', '',
        f'The {len(buyers):,} night buyers and {len(others):,} other assigned customers '
        'placed almost the same number of daytime orders after launch. '
        'Both eight-week windows count orders from 04:00 to midnight IST, including zeros.', '',
        '| Daytime orders per customer | Night buyers | No night purchase | Gap | 95% CI | p |',
        '|---|---:|---:|---:|---:|---:|',
        row('Before launch', means(buyers['before_day'], others['before_day'])),
        row('Since launch', means(buyers['after_day'], others['after_day'])),
        row('Change from baseline', means(change(buyers), change(others))), '',
        'Comparing each customer with their own baseline accounts for differences in prior '
        'order frequency. Customers chose when to shop, so these cohort differences cannot '
        'establish whether night delivery displaced daytime demand.', '',
        '### Did the randomized offer change daytime orders?', '',
        '| Daytime orders per assignee | Free delivery | Control | Gap | 95% CI | p |',
        '|---|---:|---:|---:|---:|---:|',
        row('Since launch', means(t['after_day'], c['after_day'])),
        row('Change from baseline', means(change(t), change(c))), '',
        'The post-launch interval includes zero. The trial provides no clear evidence of '
        'daytime displacement from the fee waiver. Both arms had night access, so the effect '
        'of launching night service itself remains unknown.',
    ]
