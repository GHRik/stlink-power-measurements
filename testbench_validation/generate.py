"""Regenerate validation figures from the published trace and repeat tables.

Run from the repository root: python testbench_validation/generate.py
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent
COLORS = {'Reference': '#246ba2', 'HIL': '#e38122'}


def generate(dut, *, stem=None, colors=COLORS, title=None):
    stem = stem or f'dut{dut}'
    traces = np.genfromtxt(ROOT / 'data' / f'{stem}_traces.csv', delimiter=',', names=True,
                          dtype=None, encoding='utf-8')
    with (ROOT / 'data' / f'{stem}_repeats.csv').open(newline='', encoding='utf-8') as file:
        repeats = list(csv.DictReader(file))
    fig = plt.figure(figsize=(13, 8))
    grid = fig.add_gridspec(2, 2, width_ratios=(3, 1.25), hspace=.38, wspace=.25)
    main = fig.add_subplot(grid[0, 0])
    startup = fig.add_subplot(grid[0, 1])
    centered = fig.add_subplot(grid[1, :])
    for mode, color in colors.items():
        for row in (r for r in repeats if r['mode'] == mode):
            data = traces[(traces['mode'] == mode) & (traces['repeat'] == int(row['repeat']))]
            steady = data[(data['kind'] == 'bin_100ms') & (data['time_s'] >= 5)]
            boot = data[data['kind'] == 'startup_sample']
            main.plot(steady['time_s'], steady['mean_mA'], color=color, alpha=.3, lw=.7)
            centered.plot(steady['time_s'], steady['mean_mA'] - float(row['mean_5_30_mA']),
                          color=color, alpha=.3, lw=.7)
            startup.plot(boot['time_s'], boot['mean_mA'], color=color, alpha=.3, lw=.7)
    main.set(title='Current traces · 5–30 s', xlabel='Time [s]', ylabel='Current [mA]')
    startup.set(title='Startup · 0–0.2 s', xlabel='Time [s]', ylabel='Current [mA]', xlim=(0, .2))
    centered.set(title='Same traces with each repeat mean removed · 5–30 s',
                 xlabel='Time [s]', ylabel='Current − repeat mean [mA]')
    for ax in (main, startup, centered):
        ax.grid(alpha=.22)
        ax.ticklabel_format(axis='y', style='plain', useOffset=False)
    centered.axhline(0, color='#7c8690', lw=.7, zorder=0)
    handles = [Line2D([], [], color=color, lw=2, label=f'{mode} · {sum(r["mode"] == mode for r in repeats)} repeats')
               for mode, color in colors.items()]
    fig.suptitle(title or f'DUT{dut} · Pico 2 W · empty setup() / loop() · Reference vs HIL', fontsize=15)
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(.5, .94), ncol=2, frameon=False)
    fig.text(.5, .025,
             'All completed repeats overlaid. Main panels: 100 ms means; startup: original 1 ms samples.\n'
             'The 0.2–5 s settling interval is omitted. Centering uses each repeat mean over 5–30 s.',
             ha='center', fontsize=9, color='#526171')
    fig.subplots_adjust(top=.84, bottom=.13, left=.08, right=.97)
    for extension in ('png', 'svg'):
        filename = f'{stem}_reference_vs_hil' if title is None else stem
        fig.savefig(ROOT / f'{filename}.{extension}', dpi=180)
    plt.close(fig)


def generate_usb_check():
    colors = {'A1: USB disconnected': '#289747', 'B: hub connected; port OFF': '#e38122',
              'A2: USB disconnected': '#246ba2', 'HIL: hub connected; port OFF': '#cb3541'}
    generate(1, stem='dut1_usb_aba', colors=colors,
             title='DUT1 · USB connection A → B → A vs HIL · no breadboards')
    with (ROOT / 'data/dut1_usb_aba_repeats.csv').open(newline='', encoding='utf-8') as file:
        rows = list(csv.DictReader(file))
    fig, ax = plt.subplots(figsize=(11, 6))
    for i, (mode, color) in enumerate(colors.items()):
        means = np.array([float(r['mean_mA']) for r in rows if r['mode'] == mode])
        jitter = np.linspace(-.11, .11, len(means))
        ax.scatter(i + jitter, means, color=color, s=22, alpha=.8)
        ax.errorbar(i, means.mean(), yerr=means.std(ddof=1), fmt='o', color=color,
                    markeredgecolor='black', markersize=9, capsize=7, lw=2)
        ax.text(.02, .02 + (3-i)*.045,
                f'{mode}: {means.mean():.4f} ± {means.std(ddof=1):.4f} mA (n={len(means)})',
                transform=fig.transFigure, color=color, fontsize=10)
    ax.set(xticks=range(4), xticklabels=['A1\nUSB disconnected', 'B\nHub connected\nport OFF',
                                       'A2\nUSB disconnected', 'HIL\nHub connected\nport OFF'],
           ylabel='Mean current [mA]', title='DUT1 · repeat means and session mean ± sample SD')
    ax.grid(axis='y', alpha=.22)
    fig.subplots_adjust(bottom=.29, left=.09, right=.97, top=.9)
    for extension in ('png', 'svg'):
        fig.savefig(ROOT / f'dut1_usb_aba_statistics.{extension}', dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    for dut in (1, 2, 3):
        generate(dut)
    generate(1, stem='dut1_aba',
             colors={'A1: original position': '#246ba2', 'B: DUT2 position': '#289747',
                     'A2: returned': '#a64caa'},
             title='DUT1 · direct STLINK connection · A → B → A')
    generate_usb_check()
