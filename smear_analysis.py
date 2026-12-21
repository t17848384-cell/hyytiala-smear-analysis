"""Hyytiälä SMEAR II | Summer PAR–GPP productivity and winter wind speed analysis.

Install dependencies:
    python -m pip install -r requirements.txt

Run:
    python smear_analysis.py
    python smear_analysis.py --data-dir ./data --out-dir ./results

Place the three SMEAR II data files (`smeardata_flux.csv`, `smeardata_light.csv`,
`smeardata_meteo.txt`) in `data/` (or pass `--data-dir`).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from numpy.polynomial import Polynomial

REQUIRED_FILES = [
    "smeardata_flux.csv",
    "smeardata_light.csv",
    "smeardata_meteo.txt",
]

INK = "#173247"
COLORS = ["#117568", "#315FA7", "#BE582E", "#775698", "#B58012"]


def resolve_data_dir(base: Path, explicit: Path | None = None) -> Path:
    """Locate the directory containing all three SMEAR II input files."""
    if explicit is not None:
        if all((explicit / name).is_file() for name in REQUIRED_FILES):
            return explicit
        raise FileNotFoundError(
            f"Missing one or more required SMEAR files in {explicit}: {REQUIRED_FILES}"
        )

    candidates = [base / "data", base, Path.cwd() / "data", Path.cwd()]
    for folder in candidates:
        if all((folder / name).is_file() for name in REQUIRED_FILES):
            return folder

    raise FileNotFoundError(
        "Could not find SMEAR II input files. Place smeardata_flux.csv, "
        "smeardata_light.csv, and smeardata_meteo.txt in data/ or pass --data-dir."
    )


def read_series(
    data_dir: Path,
    filename: str,
    original_name: str,
    short_name: str,
    sep: str = ",",
) -> pd.DataFrame:
    """Read a 30-minute SMEAR II series and index it by timestamp."""
    time_cols = ["Year", "Month", "Day", "Hour", "Minute", "Second"]
    df = pd.read_csv(data_dir / filename, sep=sep, usecols=time_cols + [original_name])
    df["timestamp"] = pd.to_datetime(df[time_cols])
    df = df.set_index("timestamp").sort_index()
    if not df.index.is_unique:
        raise ValueError(f"Duplicate timestamps detected in {filename}")
    df = df.rename(columns={original_name: short_name})[[short_name]]
    print(f"{filename} | rows {len(df)} | missing {df[short_name].isnull().sum()}")
    print(pd.concat([df.head(2), df.tail(2)]), end="\n\n")
    return df


def configure_plot_style() -> None:
    """Apply clean publication-oriented Matplotlib defaults."""
    plt.rcParams.update(
        {
            "font.size": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#BCCAD1",
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
        }
    )


def save_plot(fig: plt.Figure, out_dir: Path, filename: str, show: bool = False) -> None:
    fig.savefig(out_dir / filename, dpi=180, bbox_inches="tight", facecolor="white")
    if show:
        plt.show()
    plt.close(fig)


def hour_axis(ax: plt.Axes, hours: np.ndarray) -> None:
    ax.set_xticks(hours)
    ax.set_xlim(0.65, 24.35)
    ax.set_xlabel("Hour of day   (1 = 00:00–01:00, 24 = 23:00–24:00)", labelpad=10)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DFE6EB")


def december_wind(meteo: pd.DataFrame, year: int) -> pd.Series:
    """Compute 24 hourly wind speed means on 21 December for a given year."""
    day = f"{year}-12-21"
    ws = meteo.loc[day, "WS"].dropna()
    expected = pd.date_range(day, periods=48, freq="30min")
    if not ws.index.equals(expected):
        raise ValueError(f"Missing or irregular half-hourly data on {day}")
    # The timestamp at 02:00 labels the interval [02:00, 03:00).
    return ws.resample("h").mean()


def run_analysis(data_dir: Path, out_dir: Path, show: bool = False) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    configure_plot_style()

    # 1. Load data
    flux = read_series(data_dir, REQUIRED_FILES[0], "HYY_EDDY233.GPP", "GPP")
    light = read_series(data_dir, REQUIRED_FILES[1], "HYY_META.PAR", "PAR")
    meteo = read_series(data_dir, REQUIRED_FILES[2], "HYY_META.WSU336", "WS", sep="\t")

    # 2. Q1: Summer 2020 daily PAR vs. GPP
    paired = light.merge(flux, left_index=True, right_index=True, validate="one_to_one")
    summer = paired.loc["2020-06-01":"2020-08-31"].dropna(subset=["PAR", "GPP"])
    daily = summer.resample("D").mean()
    daily["pairs"] = summer.resample("D").size()
    if len(daily) != 92 or not daily["pairs"].eq(48).all():
        raise ValueError("Check coverage before comparing incomplete daily means.")
    daily.to_csv(out_dir / "q1_daily.csv", index_label="date")
    print(f"Paired half-hours {len(summer)} | complete days {len(daily)}")
    print(daily.head().round(3), end="\n\n")

    months = {6: "June", 7: "July", 8: "August"}
    rows = []
    for month, name in months.items():
        data = daily.loc[daily.index.month == month]
        x, y = data["PAR"], data["GPP"]
        r = x.corr(y, method="pearson")
        intercept, slope = Polynomial.fit(x.to_numpy(), y.to_numpy(), 1).convert().coef
        rows.append([name, len(data), r, slope, intercept, r**2])

    stats = pd.DataFrame(rows, columns=["month", "days", "r", "slope", "intercept", "R2"]).set_index("month")
    stats.to_csv(out_dir / "q1_regression.csv")
    print(stats.round(6))
    print("Largest Pearson r in this sample:", stats["r"].idxmax(), end="\n\n")

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.8), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.07, right=0.98, wspace=0.12, top=0.72, bottom=0.16)
    fig.suptitle("Daily PAR and gross primary production", x=0.07, ha="left", fontsize=18, weight="bold")
    fig.text(
        0.07,
        0.86,
        "Hyytiälä  /  Summer 2020     •     Each point represents one day. Lines show least-squares fits.",
    )
    for ax, (month, name), color in zip(axes, months.items(), COLORS):
        data = daily.loc[daily.index.month == month]
        fit = stats.loc[name]
        ax.scatter(data.PAR, data.GPP, s=44, color=color, alpha=0.78, edgecolors="white")
        line_x = np.array([data.PAR.min(), data.PAR.max()])
        ax.plot(line_x, fit.intercept + fit.slope * line_x, color=color, lw=2)
        ax.set_title(name, loc="left", color=color, weight="bold")
        ax.set_title(f"r = {fit.r:.3f}   ·   n = {len(data)}", loc="right", fontsize=11)
        ax.set_xlabel("Daily mean PAR")
        ax.set_xticks([100, 300, 500, 700])
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#DFE6EB")
    axes[0].set_ylabel("Daily mean GPP")
    save_plot(fig, out_dir, "q1_par_gpp.png", show=show)

    # 3. Q2: Hourly wind speed on 21 December 2020
    wind = december_wind(meteo, 2020)
    hours = np.arange(1, 25)
    hourly = pd.DataFrame({"hour": hours, "WS": wind})
    hourly.to_csv(out_dir / "q2_hourly_2020.csv", index_label="start")
    print(hourly.round(3).to_string())
    print(f"Mean {wind.mean():.3f} m/s")
    print(f"Maximum {wind.max():.3f} m/s at {wind.idxmax():%H:%M}")
    print(f"Minimum {wind.min():.3f} m/s at {wind.idxmin():%H:%M}", end="\n\n")

    fig, ax = plt.subplots(figsize=(11, 4.6), layout="constrained")
    ax.set_title("Hourly wind speed on 21 December 2020", loc="left", fontsize=17, weight="bold", pad=16)
    ax.plot(hours, wind.to_numpy(), lw=2.4, color=COLORS[0], marker="o", ms=6, mec="white")
    for ts, caption, offset in [(wind.idxmax(), "High", 18), (wind.idxmin(), "Low", -24)]:
        value = wind.loc[ts]
        ax.scatter(ts.hour + 1, value, s=65, color=COLORS[2], zorder=3)
        ax.annotate(
            f"{caption}  {value:.2f} m/s  ·  {ts:%H:%M}",
            (ts.hour + 1, value),
            xytext=(0, offset),
            textcoords="offset points",
            ha="left" if offset > 0 else "right",
            weight="bold",
        )
    ax.set_ylim(0, 6.2)
    ax.set_ylabel("Mean wind speed (m/s)")
    hour_axis(ax, hours)
    save_plot(fig, out_dir, "q2_wind_2020.png", show=show)

    # 4. Q3: Multi-year winter solstice wind comparison (2020–2024)
    by_year = {}
    for year in range(2020, 2025):
        series = december_wind(meteo, year)
        series.index = series.index.hour + 1
        by_year[year] = series

    comparison = pd.DataFrame(by_year)
    comparison.index.name = "hour"
    comparison.to_csv(out_dir / "q3_hourly_by_year.csv")

    summary = comparison.agg(["mean", "min", "max"]).T
    summary["min_start"] = (comparison.idxmin() - 1).map(lambda h: f"{h:02d}:00")
    summary["max_start"] = (comparison.idxmax() - 1).map(lambda h: f"{h:02d}:00")
    summary.to_csv(out_dir / "q3_summary.csv", index_label="year")
    print(summary.round(4))

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(11.8, 8.2))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.82, bottom=0.10, hspace=0.40)
    fig.suptitle("Wind speed on 21 December, 2020–2024", x=0.09, ha="left", fontsize=18, weight="bold")
    years = [str(y) for y in comparison.columns]
    layers = top.stackplot(
        hours,
        comparison.to_numpy().T,
        colors=COLORS,
        alpha=0.88,
        edgecolor="white",
        linewidth=0.7,
    )
    fig.legend(layers, years, ncol=5, frameon=False, loc="upper left", bbox_to_anchor=(0.08, 0.94))
    top.set_title("Read each band by its thickness. The top edge adds all five years.", loc="left", fontsize=12, pad=10)
    top.set_ylabel("Stacked sum (m/s)")
    hour_axis(top, hours)
    top.set_xlabel("")

    for year, color in zip(comparison.columns, COLORS):
        bottom.plot(hours, comparison[year], color=color, lw=2.2, marker="o", ms=4)
    bottom.set_title("Hourly means on a common scale", loc="left", fontsize=12, pad=10)
    bottom.set_ylabel("Mean wind speed (m/s)")
    bottom.set_ylim(0, 5.7)
    hour_axis(bottom, hours)
    save_plot(fig, out_dir, "q3_wind_comparison.png", show=show)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze Hyytiälä SMEAR II PAR, GPP, and wind observations.")
    parser.add_argument("--data-dir", type=Path, default=None, help="Directory containing SMEAR II raw data files.")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory for CSV tables and figures.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    base = Path(__file__).resolve().parent
    data_dir = resolve_data_dir(base, args.data_dir)
    out_dir = args.out_dir if args.out_dir is not None else base / "results"
    run_analysis(data_dir=data_dir, out_dir=out_dir, show=False)


if __name__ == "__main__":
    main()
