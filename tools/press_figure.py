# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib==3.11.2","pypubfigs==1.2.0","seaborn==0.13.2","numpy==2.5.5","pandas==3.1.2"]
# ///
"""Iris figure handoff for a fictional print lab. Source values are simulated."""

from __future__ import annotations

import argparse
import csv
import re
from decimal import Decimal
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
from pypubfigs import theme_simple

STUDY = Path(__file__).resolve().parents[1] / "examples/foldline/studies"
SERIES = (("first", "First", "o", "#2350A0"), ("second", "Second", "s", "#A74618"))


def load(path):
    with path.open(encoding="utf-8", newline="") as fp:
        data = list(csv.DictReader(fp))
    jobs = {}
    for r in data:
        job = r["job"]
        if not re.fullmatch(r"[0-9]{3}", job) or job in jobs:
            raise ValueError(f"Check job identifier {job!r}")
        pair = tuple(Decimal(r[k]) if r[k] else None for k in ("first_mm", "second_mm"))
        for value in pair:
            if value is not None and not (0 <= value <= 1 and value == round(value, 2)):
                raise ValueError(
                    "Review the fixed 0–1 mm scale and hundredth precision"
                )
        if pair == (None, None):
            raise ValueError(f"Empty row {job}")
        jobs[job] = pair
    if len(jobs) != 6:
        raise ValueError("Recompose this six-job demonstration for the new size")
    return dict(sorted(jobs.items()))


def words(jobs):
    pairs = [(x, y) for x, y in jobs.values() if None not in (x, y)]
    if not pairs:
        raise ValueError("Need a complete pair for this comparison")
    lower = sum(y < x for x, y in pairs)
    higher = sum(y > x for x, y in pairs)
    tie = len(pairs) - lower - higher
    lost = len(jobs) - len(pairs)
    summary = f"The offset fell on the second proof in {lower} of {len(pairs)} complete pairs."
    if higher == 1:
        job, (x, y) = next(
            (k, v) for k, v in jobs.items() if None not in v and v[1] > v[0]
        )
        summary += f" On job {job} it rose from {x:.2f} to {y:.2f} mm."
    elif higher:
        summary += f" It rose in {higher}."
    if tie:
        summary += f" Equal readings occurred in {tie}."
    if lost == 1:
        job, (x, y) = next((k, v) for k, v in jobs.items() if None in v)
        missing = "second" if y is None else "first"
        summary += f" Job {job} has no {missing} reading."
    elif lost:
        summary += f" Only one proof was recorded for {lost} jobs."
    alt = (
        "Simulated offsets in millimeters by print job. Blue circles show the first proof, orange squares the second. "
        + summary
    )
    values = []
    for job, pair in jobs.items():
        cells = [f"{v:.2f}" if v is not None else "Missing" for v in pair]
        values.append(
            '<tr><th scope="row">'
            + job
            + "</th>"
            + "".join("<td>" + c + "</td>" for c in cells)
            + "</tr>"
        )
    return summary, alt, "\n".join(values)


def draw(jobs, alt, path, compact):
    theme_simple(base_size=9 if compact else 11)
    mpl.rcParams.update(
        {
            "svg.fonttype": "none",
            "svg.hashsalt": "aura-press-v1",
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial"],
            "text.color": "#1e222b",
            "xtick.color": "#1e222b",
            "ytick.color": "#1e222b",
            "axes.labelcolor": "#1e222b",
        }
    )
    fig = plt.figure(
        figsize=(3.24, 3.24) if compact else (6.55, 3.94), facecolor="white"
    )
    left = 0.16 if compact else 0.135
    ax = fig.add_axes([left, 0.204, 0.936 - left, 0.596 if compact else 0.611])
    ax.set_xlim(0, 1)
    ax.set_ylim(5.53, -0.53)
    ax.set_yticks(range(6), list(jobs))
    ax.set_xticks([i / 5 for i in range(6)], [f"{i / 5:.1f}" for i in range(6)])
    ax.set_xlabel(
        "Offset between ink layers (mm)", labelpad=6, fontsize=9 if compact else 11
    )
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#717984")
    ax.spines["bottom"].set_linewidth(0.65)
    ax.tick_params(axis="both", length=0, pad=6)
    for i in range(6):
        ax.axvline(i / 5, zorder=0, lw=0.55, color="#d6d9e0", clip_on=False)
    for i, (job, pair) in enumerate(jobs.items()):
        if None not in pair:
            (line,) = ax.plot(
                [float(q) for q in pair], [i, i], color="#7b828e", lw=1.25, zorder=1
            )
            line.set_gid("pair-" + job)
        elif pair[1] is None:
            ax.text(
                0.95 if pair[0] < Decimal("0.56") else 0.05,
                i,
                "No second",
                ha="right" if pair[0] < Decimal("0.56") else "left",
                va="center",
                fontsize=8 if compact else 10,
                color="#333844",
            )
        else:
            ax.text(
                0.95 if pair[1] < Decimal("0.56") else 0.05,
                i,
                "No first",
                ha="right" if pair[1] < Decimal("0.56") else "left",
                va="center",
                fontsize=8 if compact else 10,
                color="#333844",
            )
        for part, (symbol, label, marker, color) in enumerate(SERIES):
            if pair[part] is None:
                continue
            y = i
            if None not in pair and abs(pair[0] - pair[1]) < Decimal("0.05"):
                y += -0.18 if part == 0 else 0.18
            (dot,) = ax.plot(
                float(pair[part]),
                y,
                marker,
                ms=(6 if compact else 8) - (part * 0.7),
                markeredgewidth=0.55,
                markeredgecolor="white",
                markerfacecolor=color,
                zorder=2,
                clip_on=False,
            )
            dot.set_gid(f"job-{job}-{symbol}")
    fig.text(
        0.035,
        0.903,
        "Job",
        ha="left",
        va="center",
        weight=700,
        fontsize=9 if compact else 11,
    )
    for j, (_, label, mark, c) in enumerate(SERIES):
        x = (0.247 + 0.324 * j) if compact else (0.21 + 0.235 * j)
        ax.plot(
            x,
            0.903,
            mark,
            ms=6 if compact else 7,
            color=c,
            transform=fig.transFigure,
            clip_on=False,
        )
        fig.text(
            x + (0.035 if compact else 0.021),
            0.903,
            label + " proof",
            ha="left",
            va="center",
            fontsize=8.5 if compact else 11,
        )
    fig.savefig(
        path,
        format="svg",
        facecolor="white",
        metadata={
            "Date": None,
            "Title": "Six simulated print jobs",
            "Description": alt,
            "Creator": "Iris and Aura demonstration with Matplotlib",
        },
    )
    plt.close(fig)
    # Keep live SVG text in a portable fallback stack.
    text = path.read_text()
    path.write_text(
        text.replace(
            "font-family: 'DejaVu Sans';",
            "font-family: 'DejaVu Sans', Arial, sans-serif;",
        )
    )
    ET.parse(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=STUDY / "proofs.csv")
    parser.add_argument("--out", type=Path, default=STUDY)
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    jobs = load(args.source)
    summary, alt, rows = words(jobs)
    for name in ("figure", "figure-narrow"):
        draw(jobs, alt, out / (name + ".svg"), "narrow" in name)
    page = (STUDY / "press.template").read_text(encoding="utf-8")
    page = (
        page.replace("@ALT@", escape(alt))
        .replace("@ROWS@", rows)
        .replace("@RESULT@", escape(summary))
    )
    (out / "press.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
