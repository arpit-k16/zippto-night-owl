"""Aggregate figures for the public report. No customer records leave memory."""
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

NAVY = '#112844'
TEAL = '#007769'
RED = '#b03c32'
GREY = '#536478'


def frame(title, subtitle, height=4):
    fig, ax = plt.subplots(figsize=(9, height))
    fig.subplots_adjust(left=.12, right=.94, top=.74, bottom=.16)
    fig.text(.055, .89, title, fontsize=16, weight='bold', color=NAVY)
    fig.text(.055, .81, subtitle, fontsize=10, color=GREY)
    ax.spines[:].set_visible(False)
    ax.tick_params(colors=GREY, length=0, pad=8)
    ax.set_axisbelow(True)
    return fig, ax


def draw(folder, weeks, conversion, effects):
    folder.mkdir(exist_ok=True)

    def save(fig, name):
        fig.savefig(folder / f'{name}.png', dpi=150, facecolor='white')
        plt.close(fig)

    fig, ax = frame('The weekly order gap narrowed after launch',
                    'Extra night orders per 100 assigned users   /   Free delivery minus control, 95% intervals')
    x = np.arange(1, 9)
    y = np.array([r.delta * 100 for r in weeks])
    width = [100 * (r.high - r.delta) for r in weeks]
    ax.grid(axis='y', color='#e6ebf0')
    ax.axhline(0, color=GREY, lw=1)
    ax.errorbar(x, y, width, color=TEAL, fmt='o-', lw=2, capsize=5, elinewidth=1.4)
    ax.set_xticks(x, [f'Week {i}' for i in x])
    ax.set_xlim(.6, 8.4)
    save(fig, 'weekly_lift')

    fig, ax = frame('About one in five customers ordered at night',
                    'Share of assigned users with a night purchase   /   Eight weeks after launch', 3.5)
    ax.set_position([.19, .19, .73, .52])
    ax.grid(axis='x', color='#e6ebf0')
    for i, (v, color) in enumerate([(conversion.control, NAVY), (conversion.treatment, TEAL)]):
        ax.barh(i, v, height=.55, color=color)
        ax.text(v + .5, i, f'{v:.2f}%', va='center', color=NAVY, weight='bold')
    ax.set_yticks([0, 1], ['Control', 'Free delivery'])
    ax.set_xlim(0, 26)
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    save(fig, 'conversion_comparison')

    fig, ax = frame('The fee waiver reduced contribution',
                    'Rupees   /   Free delivery minus control, 95% intervals')
    ax.set_position([.36, .17, .57, .54])
    ax.grid(axis='x', color='#e6ebf0')
    ax.axvline(0, color=GREY, lw=1)
    for i, r in enumerate(effects):
        ax.plot([r.low, r.high], [i, i], lw=3, color=RED if r.high < 0 else TEAL)
        ax.scatter(r.delta, i, s=70, color=NAVY, zorder=3)
    ax.set_ylim(-.5, 3.5)
    ax.set_yticks(range(4), ['Allocated margin / order', 'Allocated margin / user',
                             'Margin before store costs / user', 'Average order value'])
    save(fig, 'confidence_intervals')
