"""Render the paper’s figures from recomputed numerical results."""
from __future__ import annotations


import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

from common import DATASETS, MODELS

LABELS = ["Qwen3.5-9B", "Qwen3.5-27B", "Gemma-3-12B", "Gemma-3-27B",
          "Llama-3.1-8B", "Llama-3.3-70B"]
TITLES = ["AEOLLM-2 (0-10)", "RuVerBench", "HelpSteer2 (0-4)"]
XLABELS = ["Mean absolute score difference", "Changed judgments (%)",
           "Mean absolute score difference"]

FIGURES = {
    "order_repeat": dict(
        source="figure1_source.csv",
        measures=["repeat", "criterion_order", "score_order"],
        legend=["Same-prompt repeat", "Criterion-order reversal", "Score-order reversal"],
        limits=[0.70, 28.0, 0.40],
        ticks=[[0, .2, .4, .6], [0, 10, 20], [0, .1, .2, .3, .4]]),
    "surrounding": dict(
        source="figure2_source.csv",
        measures=["F_O_matched_repeat", "F_S_raw", "T_raw", "J_raw"],
        legend=["Same-prompt repeat", r"Reordered ($F_S$)", r"Removed ($T$)",
                r"Scored in the same call ($J$)"],
        limits=None, ticks=None, height=1.95),
}


def one(frame: pd.DataFrame, **filters) -> pd.Series:
    for key, value in filters.items():
        frame = frame[frame[key].eq(value)]
    if len(frame) != 1:
        raise ValueError(f"Expected one row for {filters}; got {len(frame)}")
    return frame.iloc[0]


def style() -> None:
    plt.rcParams.update({
        "font.family": "STIXGeneral", "font.size": 8.0, "mathtext.fontset": "stix",
        "axes.labelsize": 8.0, "axes.titlesize": 8.8, "axes.titleweight": "bold",
        "xtick.labelsize": 7.8, "ytick.labelsize": 7.8, "axes.linewidth": 0.55,
        "xtick.major.width": 0.5, "xtick.major.size": 2.2, "xtick.major.pad": 2.0,
        "ytick.major.size": 0, "ytick.major.pad": 3.2, "pdf.fonttype": 42,
        "ps.fonttype": 42, "savefig.facecolor": "white", "figure.facecolor": "white",
    })


def make_figure(name: str, source, destination) -> None:
    spec = FIGURES[name]
    data = pd.read_csv(source / spec["source"])
    if name == "order_repeat":
        # The paper plotted the numerical source rounded to eight decimal places.
        data = data.round(dict(estimate=8, ci_low=8, ci_high=8))
    data = data[data.model.isin(MODELS) & data.measure.isin(spec["measures"])]
    height = spec.get("height", 1.70)
    figure, axes = plt.subplots(1, 3, figsize=(7.0, height))
    figure.subplots_adjust(left=0.153, right=0.989, bottom=0.381 / height,
                           top=1 - 0.394 / height, wspace=0.225)
    count = len(spec["measures"])
    marks = ["^", "o", "s", "D"][:count]
    fills = ["white", "black", "white", "black"][:count]
    sizes = [2.85, 2.85, 2.85, 2.45][:count]
    offsets = [-0.24, 0.0, 0.24] if count == 3 else [-0.30, -0.10, 0.10, 0.30]
    for column, (axis, dataset) in enumerate(zip(axes, DATASETS)):
        multiplier = 100.0 if dataset == "ruverbench" else 1.0
        series = []
        for measure in spec["measures"]:
            rows = [one(data, dataset=dataset, model=model, measure=measure) for model in MODELS]
            series.append(tuple(np.array([getattr(r, f) for r in rows], float) * multiplier
                                for f in ("estimate", "ci_low", "ci_high")))
        top = max(highs.max() for _, _, highs in series)
        limit = spec["limits"][column] if spec["limits"] else top * 1.06
        if top >= limit:
            raise ValueError("Figure interval would be clipped")
        axis.set_title(TITLES[column], pad=4.2)
        axis.set_xlim(-.018 * limit, limit)
        axis.set_ylim(5.55, -.55)
        axis.set_yticks(np.arange(6))
        axis.set_yticklabels(LABELS if column == 0 else [""] * 6)
        if spec["ticks"]:
            axis.set_xticks(spec["ticks"][column])
        else:
            axis.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
        axis.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%g"))
        axis.set_xlabel(XLABELS[column], labelpad=2.6)
        for edge in ["top", "right", "left"]:
            axis.spines[edge].set_visible(False)
        axis.axvline(0, color="0.56", linewidth=.55, linestyle=(0, (2.1, 2.1)), zorder=0)
        axis.set_axisbelow(True)
        axis.grid(axis="x", color="0.91", linewidth=.4)
        for (points, lows, highs), offset, marker, fill, size in zip(series, offsets, marks, fills, sizes):
            axis.errorbar(points, np.arange(6) + offset,
                          xerr=np.vstack([points - lows, highs - points]),
                          fmt=marker, color="black", markerfacecolor=fill,
                          markeredgecolor="black", markeredgewidth=.65, markersize=size,
                          capsize=1.1, capthick=.6, elinewidth=.65,
                          linestyle="none", zorder=3, clip_on=False)
    handles = [Line2D([], [], color="black", marker=marker, linestyle="none",
                      markerfacecolor=fill, markeredgewidth=.65, markersize=3.2)
               for marker, fill in zip(marks, fills)]
    figure.legend(handles, spec["legend"], loc="upper center", bbox_to_anchor=(.571, .995),
                  ncol=count, frameon=False, fontsize=8.0, handlelength=.9,
                  handletextpad=.45, columnspacing=1.35, borderaxespad=0)
    figure.savefig(destination / f"{name}.pdf",
                   metadata={"Title": name, "Creator": "make_figures.py",
                             "CreationDate": None, "ModDate": None})
    plt.close(figure)


def run(source, destination):
    style()
    for name in FIGURES:
        make_figure(name, source, destination)
