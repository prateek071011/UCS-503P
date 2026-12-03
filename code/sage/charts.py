"""Export the dashboard's charts directly from the training report."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent / "outputs"
BG, FG, MUTED, GRID, GREEN = "#171d27", "#edf3fc", "#a9b7ca", "#344054", "#79e1bf"


def format_axis(ax):
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTED, labelsize=11)
    ax.xaxis.label.set_color(FG)
    ax.yaxis.label.set_color(FG)
    ax.title.set_color(FG)
    ax.grid(alpha=.5, color=GRID)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(GRID)


def main():
    data = json.loads((OUT / "results.json").read_text())["test"]
    rows = list(data.values())
    labels = ["3B", "7B", "14B", "SAGE", "Random mix", "Oracle"]
    colors = [GREEN if label == "SAGE" else "#829dca" for label in labels]
    fig, ax = plt.subplots(figsize=(9, 4.7), layout="constrained", facecolor=BG)
    format_axis(ax)
    ax.set(xlabel="Mean workload (billions of parameters × tokens)", ylabel="Verified pass@1 (%)")
    for index, (row, label, color) in enumerate(zip(rows, labels, colors)):
        x, y = row["compute"], row["accuracy"] * 100
        offset, alignment = ((-9, 10), "right") if index in (2, 4) else ((9, -14 if index == 3 else 6), "left")
        ax.scatter(x, y, s=80, color=color)
        ax.annotate(label, (x, y), xytext=offset, textcoords="offset points", ha=alignment, color=FG, fontsize=11)
    ax.margins(x=.12, y=.15)
    fig.savefig(OUT / "tradeoff.png", dpi=165, facecolor=BG)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), layout="constrained", facecolor=BG)
    for ax, key, title in zip(axes, ("tokens", "recorded_seconds"), ("Mean total tokens", "Mean recorded generation time (s)")):
        format_axis(ax)
        ax.set_title(title, fontsize=13)
        bars = ax.barh(labels, [row[key] for row in rows], color=colors)
        ax.invert_yaxis()
        ax.margins(x=.2)
        ax.bar_label(bars, fmt="%.2f" if key == "recorded_seconds" else "%.0f", padding=4, color=FG)
    fig.savefig(OUT / "resources.png", dpi=165, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    main()

