"""Build the README figure and the GitHub social preview from the thesis results.

Input: the aggregate result tables in results/summary/ (counts only, no product data),
produced by notebook 04 on the real data. Output:

    docs/figures/key_result.png       README figure
    docs/figures/social_preview.png   1280 x 640 image for GitHub's social preview

Usage:
    uv run python scripts/make_figures.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "results" / "summary"
OUT = ROOT / "docs" / "figures"

TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e5e5e5"
NEUTRAL = "#b8b8b8"
HIGHLIGHT = "#4d4d4d"
MODEL_COLORS = {  # fixed categorical order (validated reference palette, slots 1-4)
    "KNN": "#257de0",
    "SARIMA": "#f47230",
    "Linear": "#00b894",
    "Quadratic": "#f2a600",
}
MODEL_EN = {"KNN": "KNN", "SARIMA": "SARIMA", "Lineal": "Linear", "Cuadrático": "Quadratic"}


def load() -> dict:
    tasa = pd.read_csv(SUMMARY / "resumen_tasa_previsibilidad_MASE.csv").set_index("Target").loc["cantidad"]
    universo = pd.read_csv(SUMMARY / "embudo_universo.csv")["SKUs"].tolist()
    winners = pd.read_csv(SUMMARY / "resumen_ganadores_FILTRADOS_cantidad_CV_MASE.csv")
    winners["Model"] = winners["Modelo"].map(MODEL_EN)
    winners = winners.set_index("Model")["F_48_NP"].reindex(list(MODEL_COLORS))
    relevant = int(tasa["Universo Relevante (N=2115)"])
    return {
        "catalog": int(universo[0]),
        "relevant": relevant,
        "modeled": int(tasa["Total Modelados (CV)"]),
        "predictable": int(tasa["Predecibles (MASE < 1)"]),
        "winners": winners,
    }


def style_axis(ax) -> None:
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=TEXT_2, length=0)


def draw_funnel(ax, d: dict, fs: float) -> None:
    stages = [
        ("Product catalog", d["catalog"], NEUTRAL),
        ("Relevant SKUs\n(sold in each of the last 4 years)", d["relevant"], NEUTRAL),
        ("Enough history for\nrolling-origin CV", d["modeled"], NEUTRAL),
        ("Forecastable\n(MASE < 1)", d["predictable"], HIGHLIGHT),
    ]
    y = list(range(len(stages)))[::-1]
    ax.barh(y, [s[1] for s in stages], color=[s[2] for s in stages], height=0.62)
    for yi, (label, value, _) in zip(y, stages):
        ax.text(value + d["catalog"] * 0.015, yi, f"{value:,}", va="center", ha="left",
                color=TEXT, fontsize=fs, fontweight="bold")
    ax.set_yticks(y, [s[0] for s in stages], fontsize=fs * 0.85, color=TEXT)
    ax.set_xlim(0, d["catalog"] * 1.22)
    ax.set_xticks([])
    style_axis(ax)
    ax.set_title("From catalog to forecastable core", loc="left", fontsize=fs * 1.05, color=TEXT, pad=10)


def draw_winners(ax, d: dict, fs: float) -> None:
    w = d["winners"]
    total = w.sum()
    y = list(range(len(w)))[::-1]
    ax.barh(y, w.values, color=[MODEL_COLORS[m] for m in w.index], height=0.62)
    for yi, (model, value) in zip(y, w.items()):
        ax.text(value + total * 0.012, yi, f"{value}  ({value / total:.1%})", va="center", ha="left",
                color=TEXT, fontsize=fs)
    ax.set_yticks(y, list(w.index), fontsize=fs * 0.95, color=TEXT)
    ax.set_xlim(0, w.max() * 1.45)
    ax.set_xticks([])
    style_axis(ax)
    ax.set_title(f"Winning model among the {total} forecastable SKUs", loc="left", fontsize=fs * 1.05,
                 color=TEXT, pad=10)


def key_result(d: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), dpi=150, gridspec_kw={"width_ratios": [1.15, 1]})
    fig.patch.set_facecolor("white")
    share = d["predictable"] / d["relevant"]
    fig.suptitle(f"{share:.1%} of relevant SKUs beat the seasonal naïve forecast; "
                 f"the other {1 - share:.1%} call for reactive reorder policies",
                 x=0.02, ha="left", fontsize=14, color=TEXT, fontweight="bold")
    draw_funnel(axes[0], d, 11.5)
    draw_winners(axes[1], d, 11.5)
    fig.text(0.02, 0.015, "Demand in units, dataset F_48_NP (IQR-filtered, 48 months, pre-pandemic). "
             "MASE averaged over 3 rolling-origin folds of 12 months.", fontsize=9, color=TEXT_2)
    fig.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(OUT / "key_result.png", facecolor="white")
    plt.close(fig)


def social_preview(d: dict) -> None:
    fig = plt.figure(figsize=(12.8, 6.4), dpi=100)
    fig.patch.set_facecolor("white")
    share = d["predictable"] / d["relevant"]
    fig.text(0.05, 0.86, "Hybrid demand forecasting & inventory segmentation", fontsize=26,
             color=TEXT, fontweight="bold")
    fig.text(0.05, 0.79, "Linear · Quadratic · SARIMA · KNN compete per SKU on rolling-origin MASE",
             fontsize=15, color=TEXT_2)
    fig.text(0.05, 0.735, f"{share:.1%} of relevant SKUs beat the seasonal naïve forecast  ·  "
             "Thesis, Universidad Paraguayo Alemana, 2025", fontsize=15, color=TEXT_2)
    ax1 = fig.add_axes([0.24, 0.08, 0.30, 0.52])
    ax2 = fig.add_axes([0.67, 0.08, 0.22, 0.52])
    draw_funnel(ax1, d, 13)
    draw_winners(ax2, d, 13)
    ax2.set_title("Winning model (forecastable SKUs)", loc="left", fontsize=13.5, color=TEXT, pad=10)
    fig.savefig(OUT / "social_preview.png", facecolor="white")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    d = load()
    key_result(d)
    social_preview(d)
    print(f"Figures written to {OUT}")


if __name__ == "__main__":
    main()
