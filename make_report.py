#!/usr/bin/env python3
"""
MatrixBench report generator
============================
Reads results/raw.csv and produces:

  results/summary.csv            median / mean / std / min / max per language+variant+size
  results/RESULTS.md             tables (the whiteboard table: rows = size, columns = language)
  results/charts/*.png           the graphs
  README.md                      the results section between the RESULTS markers is refreshed

    python make_report.py [--results results]
"""
import argparse
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent

# Display order: the six languages from the original brief first, then extras.
ORDER = ["C", "C++", "Java", "R", "Python", "MATLAB", "Octave", "JavaScript"]
COLORS = {
    "C": "#1f4e79", "C++": "#2e86c1", "Java": "#e67e22", "JavaScript": "#f1c40f",
    "Python": "#27ae60", "R": "#8e44ad", "MATLAB": "#c0392b", "Octave": "#e74c3c",
}


def label(lang, variant):
    if lang == "Python" and variant == "vectorized":
        return "Python (NumPy)"
    if variant == "loops" and lang in ("C", "C++", "Java", "JavaScript"):
        return lang
    return f"{lang} ({variant})"


def style(lang, variant):
    return dict(color=COLORS.get(lang, "#555"),
                linestyle="--" if variant == "vectorized" else "-",
                marker="s" if variant == "vectorized" else "o")


def fmt_seconds(v):
    if v >= 10:
        return f"{v:.2f}"
    if v >= 1:
        return f"{v:.3f}"
    if v >= 0.001:
        return f"{v:.4f}"
    return f"{v:.5f}"


def k(n):
    return f"{n // 1000}k" if n % 1000 == 0 else str(n)


# --------------------------------------------------------------------------- #
def load(results):
    raw = pd.read_csv(results / "raw.csv")
    g = raw.groupby(["language", "variant", "n"])["seconds"]
    s = g.agg(["median", "mean", "std", "min", "max", "count"]).reset_index()
    s["std"] = s["std"].fillna(0.0)
    s["label"] = [label(a, b) for a, b in zip(s["language"], s["variant"])]
    s["ns_per_cell"] = s["median"] / (s["n"] ** 2) * 1e9
    s["_o"] = [ORDER.index(x) if x in ORDER else 99 for x in s["language"]]
    s["_v"] = (s["variant"] != "loops").astype(int)
    s = s.sort_values(["_o", "_v", "n"]).drop(columns=["_o", "_v"])
    return raw, s


def series_list(s):
    seen, out = set(), []
    for _, r in s.iterrows():
        key = (r["language"], r["variant"])
        if key not in seen:
            seen.add(key)
            out.append(key)
    return out


def axis_k(ax, sizes):
    ax.set_xticks(sizes)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{k(int(v))} × {k(int(v))}"))


def place_labels(ax, items, x, min_gap_pt=12.5):
    """Direct line labels at x, nudged apart so they never overlap (works for log and linear axes)."""
    min_gap_px = min_gap_pt * ax.figure.dpi / 72          # points -> pixels, independent of the figure dpi
    items = sorted(items, key=lambda t: t[1])
    disp = [ax.transData.transform((x, y))[1] for _, y, _ in items]
    for i in range(1, len(disp)):
        disp[i] = max(disp[i], disp[i - 1] + min_gap_px)
    inv = ax.transData.inverted()
    for (text, y, color), d in zip(items, disp):
        ys = inv.transform((0, d))[1]
        ax.annotate(text, (x, y), xytext=(x * 1.025, ys), textcoords="data", fontsize=9, color=color,
                    va="center", fontweight="bold",
                    arrowprops=dict(arrowstyle="-", color=color, lw=0.6, alpha=0.6, shrinkA=0, shrinkB=2))


def chart_time(s, path, log=True, subset=None, title=None):
    fig, ax = plt.subplots(figsize=(12, 6.8))
    sizes = sorted(s["n"].unique())
    ends = []
    for lang, variant in series_list(s):
        if subset is not None and (lang, variant) not in subset:
            continue
        d = s[(s.language == lang) & (s.variant == variant)]
        st = style(lang, variant)
        ax.plot(d["n"], d["median"], linewidth=2.2, markersize=7, **st)
        ax.fill_between(d["n"], d["min"], d["max"], color=st["color"], alpha=0.10, linewidth=0)
        last = d.iloc[-1]
        ends.append((f"{label(lang, variant)}  {fmt_seconds(last['median'])} s", last["median"], st["color"]))
    if log:
        ax.set_yscale("log")
    axis_k(ax, sizes)
    ax.set_xlim(min(sizes) * 0.95, max(sizes) * 1.38)
    ax.set_xlabel("Matrix size (N × N)")
    ax.set_ylabel("Time to create + fill the matrix (seconds" + (", log scale)" if log else ")"))
    ax.set_title(title or "Matrix creation time by language", fontsize=14, fontweight="bold")
    ax.grid(True, which="both", alpha=0.25)
    fig.text(0.01, 0.005, "Line = median of repeated runs · shaded band = min–max · dashed = vectorised / idiomatic variant",
             fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.02, 1, 1))      # finalise the layout first, so label spacing is measured correctly
    place_labels(ax, ends, max(sizes))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_per_cell(s, path):
    fig, ax = plt.subplots(figsize=(11, 6))
    sizes = sorted(s["n"].unique())
    for lang, variant in series_list(s):
        d = s[(s.language == lang) & (s.variant == variant)]
        ax.plot(d["n"], d["ns_per_cell"], label=label(lang, variant), linewidth=2, markersize=6, **style(lang, variant))
    ax.set_yscale("log")
    axis_k(ax, sizes)
    ax.set_xlabel("Matrix size (N × N)")
    ax.set_ylabel("Nanoseconds per matrix element (log scale)")
    ax.set_title("Cost per element — a flat line means perfect O(N²) scaling", fontsize=14, fontweight="bold")
    ax.grid(True, which="both", alpha=0.25)
    ax.legend(loc="center right", fontsize=9, ncol=2, framealpha=0.95)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_bar(s, path):
    nmax = s["n"].max()
    d = s[s.n == nmax].sort_values("median")
    fig, ax = plt.subplots(figsize=(11, max(4, 0.55 * len(d) + 1.8)))
    colors = [COLORS.get(l, "#555") for l in d["language"]]
    hatch = ["//" if v == "vectorized" else "" for v in d["variant"]]
    bars = ax.barh(d["label"], d["median"], xerr=d["std"], color=colors, edgecolor="white", capsize=3)
    for b, h in zip(bars, hatch):
        b.set_hatch(h)
    ax.set_xscale("log")
    ax.invert_yaxis()
    for y, (_, r) in enumerate(d.iterrows()):
        ax.text((r["median"] + r["std"]) * 1.12, y, f"{fmt_seconds(r['median'])} s", va="center", fontsize=9)
    ax.set_xlim(right=d["median"].max() * 6)
    ax.set_xlabel("Seconds (log scale)")
    ax.set_title(f"Leaderboard at {k(nmax)} × {k(nmax)} (median, error bar = ±1 std dev)", fontsize=14, fontweight="bold")
    ax.grid(True, axis="x", which="both", alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# --------------------------------------------------------------------------- #
def md_table(s, value, sizes, cols, fmt):
    head = "| Size | " + " | ".join(label(*c) for c in cols) + " |"
    sep = "|---|" + "---:|" * len(cols)
    lines = [head, sep]
    for n in sizes:
        cells = []
        for lang, variant in cols:
            d = s[(s.language == lang) & (s.variant == variant) & (s.n == n)]
            cells.append(fmt(d.iloc[0]) if len(d) else "–")
        lines.append(f"| {k(n)} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def build_markdown(s, raw, sysinfo):
    sizes = sorted(s["n"].unique())
    cols = series_list(s)
    reps = int(raw.groupby(["language", "variant", "n"])["run"].count().max())
    nmax = max(sizes)

    out = []
    if sysinfo:
        tools = "; ".join(f"{a}: {b}" for a, b in sysinfo.get("tools", {}).items())
        out.append(f"> **Machine:** {sysinfo.get('cpu', '?')} · {sysinfo.get('logical_cores', '?')} logical core(s) · "
                   f"{sysinfo.get('ram_gb', '?')} GB RAM · {sysinfo.get('os', '?')}  \n"
                   f"> **Run date:** {sysinfo.get('date', '?')} · **Repetitions:** up to {reps} per size  \n"
                   f"> **Toolchains:** {tools}\n")
    out.append("### Median time in seconds (rows = matrix size, columns = language)\n")
    out.append(md_table(s, "median", sizes, cols, lambda r: fmt_seconds(r["median"])))
    out.append("\n### Run-to-run spread (±1 standard deviation, seconds)\n")
    out.append(md_table(s, "std", sizes, cols, lambda r: f"±{fmt_seconds(r['std'])}" if r["count"] > 1 else "–"))

    nmin = min(sizes)
    ideal = (nmax / nmin) ** 2
    first = s[s.n == nmin].set_index("label")["median"]
    d = s[s.n == nmax].sort_values("median").reset_index(drop=True)
    d["growth"] = [r["median"] / first[r["label"]] if r["label"] in first.index and first[r["label"]] > 0 else float("nan")
                   for _, r in d.iterrows()]
    fastest = d.loc[0, "median"]
    out.append(f"\n### Leaderboard at {k(nmax)} × {k(nmax)}\n")
    out.append(f"| Rank | Language | Median (s) | Slower than fastest | ns per element | Growth {k(nmin)}→{k(nmax)} (ideal {ideal:.0f}×) |")
    out.append("|---:|---|---:|---:|---:|---:|")
    for i, r in d.iterrows():
        ratio = r["median"] / fastest
        out.append(f"| {i + 1} | {r['label']} | {fmt_seconds(r['median'])} | "
                   f"{'—' if i == 0 else f'{ratio:,.1f}×'} | {r['ns_per_cell']:.1f} | {r['growth']:.1f}× |")

    # ---- data-driven observations (regenerated on every run, so they never go stale)
    obs = []
    slow = d.iloc[-1]
    obs.append(f"**Fastest at {k(nmax)}:** {d.loc[0, 'label']} ({fmt_seconds(fastest)} s). "
               f"**Slowest:** {slow['label']} ({fmt_seconds(slow['median'])} s), "
               f"{slow['median'] / fastest:,.0f}× slower.")
    for lang in d["language"].unique():
        a = d[(d.language == lang) & (d.variant == "loops")]
        b = d[(d.language == lang) & (d.variant == "vectorized")]
        if len(a) and len(b):
            obs.append(f"**{lang}:** the vectorised version is {a.iloc[0]['median'] / b.iloc[0]['median']:,.1f}× "
                       f"faster than hand-written loops at {k(nmax)}.")
    noisy = s[(s.n == nmax) & (s["count"] > 1) & (s["std"] / s["median"] > 0.25)]
    if len(noisy):
        obs.append("**Noisy at the largest size (std dev > 25 % of the median):** " +
                   ", ".join(noisy["label"]) + " — treat small differences with caution; the min–max band in the charts shows the spread.")
    out.append("\n### What the data says\n")
    out += [f"- {o}" for o in obs]
    return "\n".join(out) + "\n"


def refresh_readme(md_block, readme_path):
    if not readme_path.exists():
        return
    text = readme_path.read_text(encoding="utf-8")
    pat = re.compile(r"(<!-- RESULTS:START -->)(.*?)(<!-- RESULTS:END -->)", re.S)
    if pat.search(text):
        readme_path.write_text(pat.sub(lambda m: m.group(1) + "\n" + md_block + "\n" + m.group(3), text),
                               encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(ROOT / "results"))
    args = ap.parse_args()
    results = Path(args.results)
    charts = results / "charts"
    charts.mkdir(parents=True, exist_ok=True)

    raw, s = load(results)
    s.round(9).to_csv(results / "summary.csv", index=False)
    sysinfo = {}
    if (results / "system.json").exists():
        sysinfo = json.loads((results / "system.json").read_text())

    # 1. main graph (log scale so slow and fast languages share one picture)
    chart_time(s, charts / "time_vs_size_log.png", log=True,
               title="Time to create an N × N matrix, by language (log scale)")
    # 2. zoom on the fast group, linear scale (the log chart hides how big the gaps really are)
    nmax = s["n"].max()
    fast = {(r.language, r.variant) for r in s[s.n == nmax].itertuples() if r.median < 1.0}
    if len(fast) >= 2:
        chart_time(s, charts / "time_vs_size_linear_fast.png", log=False, subset=fast,
                   title="Zoom on the fast languages (linear scale, 5k < 1 s)")
    # 3. cost per element, 4. leaderboard
    chart_per_cell(s, charts / "cost_per_element.png")
    chart_bar(s, charts / "leaderboard.png")

    md = build_markdown(s, raw, sysinfo)
    (results / "RESULTS.md").write_text("# Results\n\n" + md, encoding="utf-8")
    refresh_readme(md, ROOT / "README.md")
    print("Wrote summary.csv, RESULTS.md, charts/ and refreshed README.md")


if __name__ == "__main__":
    main()
