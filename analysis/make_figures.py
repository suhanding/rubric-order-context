"""Render the paper and supplementary figures from rebuilt results."""
from __future__ import annotations

from io import StringIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

from common import DATASETS, MODELS
from rq1_order import QUESTIONS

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


def question_flip_figure(data: pd.DataFrame) -> Figure:
    """Plot strict flips by original question ID, with one panel per judge."""
    rows = data.set_index(["model", "question_id"], verify_integrity=True)
    if len(rows) != len(MODELS) * len(QUESTIONS) or not rows.observations_per_rate.eq(480).all():
        raise ValueError("Expected 480 comparisons for every AEOLLM-2 model and question")

    ink, muted = "#162B3F", "#455B6E"
    series = [
        ("repeat", "Same-prompt repeat", "^", "#505F70", -.215),
        ("criterion_order", "Criterion-order reversal", "o", "#006CA6", 0),
        ("score_order", "Score-order reversal", "s", "#BE4A13", .215),
    ]
    figure = Figure(figsize=(12.25, 9.8), facecolor="white")
    axes = figure.subplots(3, 2)
    figure.subplots_adjust(left=.077, right=.984, bottom=.111, top=.822, wspace=.18, hspace=.50)
    figure.text(.037, .951, "Report-pair ranking flips by question", color=ink, weight="bold", size=20)
    figure.text(.038, .916, "AEOLLM-2   /   Strict preference reversals across six judges and ten questions",
                size=12, color=muted)
    handles = [Line2D([], [], marker=marker, markersize=7, linestyle="none", color=color, label=label)
               for _, label, marker, color, _ in series]
    figure.legend(handles=handles, loc="upper left", bbox_to_anchor=(.031, .895), ncol=3,
                  frameon=False, columnspacing=2.2, handlelength=1.15, handletextpad=.38,
                  borderaxespad=0, fontsize=11.5, labelcolor=ink)

    x = np.arange(len(QUESTIONS))
    for model, label, axis in zip(MODELS, LABELS, axes.flat, strict=True):
        panel = rows.loc[model].loc[list(QUESTIONS)]
        axis.set_ylim(-3.4, 53.4)
        axis.set_xlim(-.52, len(x) - .48)
        ticks = range(0, 51, 10)
        axis.set_yticks(ticks, [f"{i}%" for i in ticks], fontsize=10)
        axis.set_xticks(x, QUESTIONS, fontsize=10.5)
        axis.tick_params(length=0, pad=5, labelcolor=muted)
        axis.spines[:].set_visible(False)
        axis.set_axisbelow(True)
        axis.grid(axis="y", linewidth=.65, color="#DFE6EC")
        axis.axhline(0, color="#A4B4C2", linewidth=.7)
        axis.text(0, 1.075, label, transform=axis.transAxes, va="center", color=ink,
                  fontsize=13, weight="bold")
        axis.text(.584, 1.075, "Mean", transform=axis.transAxes, ha="right", va="center",
                  color=muted, fontsize=10)
        for i, (key, _, marker, color, offset) in enumerate(series):
            counts = panel[f"{key}_flips"]
            rates = counts / panel.observations_per_rate
            if not rates.between(0, .50).all():
                raise ValueError(f"Check the flip-rate axis limits for {model} ({key})")
            axis.scatter(x + offset, 100 * rates, s=34, marker=marker, color=color,
                         linewidths=0, zorder=3, label=key)
            mean = counts.sum() / panel.observations_per_rate.sum()
            axis.text(.706 + i * .139, 1.075, f"{mean:.1%}", ha="right", va="center",
                      transform=axis.transAxes, fontsize=10.5, color=color, weight="bold")
    figure.text(.51, .052, "Question ID", fontsize=11.5, ha="center", color=ink, weight="bold")
    figure.text(.51, .018, "Each rate uses 480 comparisons of 120 report pairs. "
                "Ties count as non-flips. Means use all ten questions.",
                ha="center", color=muted, fontsize=10.4)
    return figure


def alignment_figure(data: pd.DataFrame) -> Figure:
    """Show matched minus mismatched agreement for the full Table 3 populations."""
    # The separate RuVerBench sensitivity analysis excludes single-requirement answers.
    full = data[data.population.eq("all")].set_index(["dataset", "model"], verify_integrity=True)
    expected = pd.MultiIndex.from_product([DATASETS, MODELS])
    if set(full.index) != set(expected):
        raise ValueError("Expected one full-population contrast per dataset and judge")
    panels = {
        "aeollm2": ("AEOLLM-2", "Pair accuracy (pp)", "pair_accuracy", 1200),
        "ruverbench": ("RuVerBench", "Label accuracy (pp)", "label_accuracy", 1615),
        "helpsteer2": ("HelpSteer2", "Mean attribute Spearman ρ", "mean_attribute_spearman", 5190),
    }
    ink, muted = "#162B3F", "#465E72"
    positive, negative = "#00786F", "#954276"
    grid, baseline = "#DFE7EC", "#8497A7"
    figure = Figure(figsize=(13.6, 6.3), facecolor="white")
    figure.text(.032, .911, "Agreement with human judgments by order alignment",
                fontsize=21, color=ink, weight="bold")
    figure.text(.033, .846, "Mean for matched orders (OO, RR) minus mean for mismatched orders (RO, OR)",
                color=muted, fontsize=13.1)
    for x, color, label in ((.033, negative, "Higher with mismatched orders"),
                            (.357, positive, "Higher with matched orders")):
        figure.add_artist(Rectangle((x, .772), .017, .021, transform=figure.transFigure,
                                    facecolor=color, edgecolor="none"))
        figure.text(x + .026, .782, label, color=ink, va="center", fontsize=12)
    for y in (.727, .079):
        figure.add_artist(Line2D([.032, .971], [y, y], transform=figure.transFigure,
                                 color=grid, linewidth=.8))
    width, gap = .248, .027
    top, bottom = .579, .158
    figure.text(.033, .612, "Judge", fontsize=12.1, weight="bold", color=muted, va="center")
    for i, label in enumerate(LABELS):
        y = top - (i + .5) * (top - bottom) / len(LABELS)
        figure.text(.033, y, label, fontsize=12.5, va="center", color=ink)

    for k, dataset in enumerate(DATASETS):
        title, unit, metric, n = panels[dataset]
        panel = full.loc[dataset].loc[list(MODELS)]
        if not panel.metric.eq(metric).all() or not panel.n_per_run.eq(n).all():
            raise ValueError(f"Unexpected agreement metric or population for {dataset}")
        rho = dataset == "helpsteer2"
        values = panel.matched_minus_mismatched.to_numpy() * (1 if rho else 100)
        limits = (-.0345, .0175) if rho else (-4., 8.75)
        if not ((values > limits[0]) & (values < limits[1])).all():
            raise ValueError(f"Check the alignment axis limits for {dataset}")
        ticks = [-.03, -.02, -.01, 0, .01] if rho else [-2, 0, 2, 4, 6, 8]
        tick_labels = ["0" if t == 0 else f"{t:+.{2 if rho else 0}f}".replace("-", "−")
                       for t in ticks]
        left = .174 + k * (width + gap)
        axis = figure.add_axes([left, bottom, width, top - bottom], facecolor="white")
        figure.text(left + width / 2, .666, title, ha="center", va="center",
                    fontsize=15, weight="bold", color=ink)
        figure.text(left + width / 2, .612, unit, ha="center", va="center", fontsize=11.9, color=muted)
        axis.set_xlim(limits)
        axis.set_ylim(len(MODELS) - .5, -.5)
        axis.set_xticks(ticks, tick_labels)
        axis.tick_params(axis="x", length=0, pad=7, labelsize=10.9, labelcolor=muted)
        axis.set_yticks([])
        axis.spines[:].set_visible(False)
        for tick in ticks:
            axis.axvline(tick, color=baseline if tick == 0 else grid,
                         linewidth=1.1 if tick == 0 else .65, zorder=0)
        for i, value in enumerate(values):
            color = positive if value > 0 else negative
            axis.barh(i, value, height=.40, color=color, zorder=2)
            label = f"{value:+.{4 if rho else 2}f}".replace("-", "−")
            axis.annotate(label, xy=(value, i), xytext=(4.3 if value > 0 else -4.3, 0),
                          textcoords="offset points", va="center", ha="left" if value > 0 else "right",
                          color=color, fontsize=11.8, weight="bold",
                          bbox=dict(facecolor="white", edgecolor="none", pad=.8))
    figure.text(.033, .029, "Each condition averages two runs. Differences are descriptive. "
                "The first two panels use percentage points (pp).", color=muted, fontsize=11.1)
    return figure


def make_supplement(source, destination, stem, draw, *, title, salt):
    data = pd.read_csv(source / f"{stem}.csv")
    # Keep SVG IDs, metadata and line endings stable across runs and checkouts.
    with plt.rc_context({"font.family": "DejaVu Sans", "svg.fonttype": "path",
                         "svg.hashsalt": salt}):
        figure = draw(data)
        svg = StringIO()
        figure.savefig(svg, format="svg", metadata={"Title": title, "Date": None})
    lines = (line.rstrip() for line in svg.getvalue().splitlines())
    (destination / f"{stem}.svg").write_text(
        "\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def run(source, destination):
    with plt.rc_context():
        style()
        for name in FIGURES:
            make_figure(name, source, destination)
    make_supplement(source, destination, "report_pair_flips_by_question", question_flip_figure,
                    title="AEOLLM-2 report-pair ranking flips by question", salt="aeollm2-question-flips")
    make_supplement(source, destination, "order_alignment", alignment_figure,
                    title="Human agreement under matched and mismatched orders", salt="order-alignment")
