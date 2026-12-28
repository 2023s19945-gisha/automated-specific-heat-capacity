"""Analyze the six Experiment 26 trials without changing the workbook.

Oil 1 and Oil 2 use adjusted time axes in the supplied workbook.
Their cooling times and specific heat calculations are illustrative only.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

BASE = Path(__file__).resolve().parent
DEFAULT_BOOK = BASE / "17220 al eaperiment data.xlsx"

# Reference values (J / kg K) used in the progress report.
C_WATER = 4180
C_COPPER = 385
C_ALUMINIUM = 900
C_OIL_REF = 2000  # Approximate comparison value, not a certified standard.

TRIALS = {
    "without lid 1": ("Water open 1", "#2864A3", "-", "Measured"),
    "without lid 2": ("Water open 2", "#71A5D5", "-", "Measured"),
    "with lid": ("Water lid 1", "#087F6B", "-", "Measured"),
    "with lid 2": ("Water lid 2", "#43B795", "-", "Measured"),
    "oil 1": ("Oil 1", "#D28624", "--", "Adjusted time axis"),
    "oil 2": ("Oil 2", "#A75C12", "--", "Adjusted time axis"),
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.labelcolor": "#22303C",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def read_trials(book):
    """Read the original temperature and time columns in their original order."""
    all_sheets = pd.read_excel(book, sheet_name=None)
    all_sheets = {name.strip(): data for name, data in all_sheets.items()}
    data = {}

    for key in TRIALS:
        raw = all_sheets[key]
        t = raw["Time_s"].to_numpy(dtype=float)
        T = raw["Temperature_C"].to_numpy(dtype=float)
        if len(t) < 3 or not np.isfinite(t).all() or not np.isfinite(T).all():
            raise ValueError(f"{key}: missing or invalid data")
        if np.any(np.diff(t) <= 0):
            raise ValueError(f"{key}: time must increase")
        # Do not smooth, rescale or replace readings.
        data[key] = (t, T)

    weights = all_sheets["Weight Analysis"].copy()
    weights["Dataset"] = weights["Dataset"].str.strip()
    return data, weights.set_index("Dataset")


def fit_cooling(t, T, ambient):
    """Fit the Newton cooling model T = Ta + (T0 - Ta) exp(-k t)."""
    if ambient >= min(T):
        raise ValueError("Ambient temperature must be below all fitted readings.")

    def model(time, k):
        return ambient + (T[0] - ambient) * np.exp(-k * time)

    x = t - t[0]
    k = curve_fit(model, x, T, p0=[0.002], bounds=(0, np.inf))[0][0]
    predicted = model(x, k)
    residual = T - predicted
    rmse = np.sqrt(np.mean(residual**2))
    r2 = 1 - np.sum(residual**2) / np.sum((T - np.mean(T))**2)
    return k, predicted, residual, rmse, r2


def heat_capacity(weights, water_key, oil_key, duration):
    """Illustrative ratio method; assumes equal cooling conductance and ambient."""
    w, o = weights.loc[water_key], weights.loc[oil_key]
    mw = w["Initial liquid (g)"] / 1000
    mo = o["Initial liquid (g)"] / 1000
    # Vessel and lid heat capacity during the covered cooling runs.
    cw_vessel = (w["Calorimeter (g)"] * C_COPPER + w["Lid (g)"] * C_ALUMINIUM) / 1000
    co_vessel = (o["Calorimeter (g)"] * C_COPPER + o["Lid (g)"] * C_ALUMINIUM) / 1000
    cw_total = mw * C_WATER + cw_vessel
    estimate = (cw_total * duration[oil_key] / duration[water_key] - co_vessel) / mo
    difference = abs(estimate - C_OIL_REF) / C_OIL_REF * 100
    return estimate, difference


def save(fig, output, filename):
    fig.savefig(output / filename, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def add_note(fig, note):
    fig.text(0.06, 0.02, note, fontsize=9, color="#4A5560", wrap=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, default=DEFAULT_BOOK)
    parser.add_argument("--ambient", type=float, default=25.0,
                        help="Assumed or independently measured ambient temperature in °C")
    parser.add_argument("--out", type=Path, default=BASE / "graphs")
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    data, weights = read_trials(args.workbook)

    # 1. Fit the cooling curves and save per-trial statistics.
    stats, fits, duration = [], {}, {}
    for key, (t, T) in data.items():
        k, predicted, residual, rmse, r2 = fit_cooling(t, T, args.ambient)
        fits[key] = (predicted, residual)
        duration[key] = t[-1] - t[0]
        stats.append({
            "Trial": TRIALS[key][0],
            "Time provenance": TRIALS[key][3],
            "Samples": len(t),
            "Cooling time (s)": duration[key],
            "Sampling interval median (s)": np.median(np.diff(t)),
            "k (1/s)": k,
            "RMSE (C)": rmse,
            "R_squared": r2,
            "Ambient used (C)": args.ambient,
        })
    summary = pd.DataFrame(stats)
    summary.to_csv(out / "cooling_statistics.csv", index=False)

    # 2. All six temperature-time curves.
    fig, ax = plt.subplots(figsize=(10, 6))
    for key, (t, T) in data.items():
        label, color, ls, provenance = TRIALS[key]
        if provenance != "Measured":
            label += " (adjusted times)"
        ax.plot(t, T, color=color, ls=ls, lw=2, label=label)
    ax.set(title="Cooling curves: water and coconut oil", xlabel="Elapsed time (s)",
           ylabel="Temperature (°C)", xlim=(0, None))
    ax.grid(alpha=.23)
    ax.legend(frameon=False, ncol=2)
    add_note(fig, "Water: recorded times. Oil: adjusted time axes, not independent cooling measurements.")
    fig.tight_layout(rect=[0, .07, 1, 1])
    save(fig, out, "01_cooling_curves.png")

    # 3. Water-only curves and fitted Newton cooling model.
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), sharex=True, sharey=True)
    for ax, key in zip(axes.flat, list(TRIALS)[:4]):
        t, T = data[key]
        label, color, _, _ = TRIALS[key]
        ax.plot(t, T, color=color, lw=2, label="Measured")
        ax.plot(t, fits[key][0], color="#253443", ls="--", lw=1.4, label="Newton fit")
        ax.set_title(label)
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Temperature (°C)")
        ax.grid(alpha=.2)
        ax.legend(frameon=False, fontsize=9)
        row = summary.loc[summary["Trial"] == label].iloc[0]
        ax.text(.97, .62, f"RMSE = {row['RMSE (C)']:.3f} °C",
                transform=ax.transAxes, ha="right", fontsize=9)
    fig.suptitle("Measured water cooling and Newton's law", fontsize=15, fontweight="bold")
    add_note(fig, f"Ambient temperature used for the model: {args.ambient:g} °C (default 25 °C is an assumption).")
    fig.tight_layout(rect=[0, .06, 1, .95])
    save(fig, out, "02_water_newton_fits.png")

    # 4. Residuals show model mismatch, not the sensor's calibration error.
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for key, (t, _) in data.items():
        label, color, ls, provenance = TRIALS[key]
        if provenance != "Measured":
            label += " (adjusted times)"
        ax.plot(t, fits[key][1], color=color, ls=ls, lw=1.5, label=label)
    ax.axhline(0, color="#53616B", lw=1)
    ax.set(title="Newton cooling fit residuals", xlabel="Elapsed time (s)",
           ylabel="Measured / supplied temperature − fitted temperature (°C)")
    ax.grid(alpha=.2)
    ax.legend(frameon=False, fontsize=9, ncol=2, loc="best")
    add_note(fig, f"Model uses ambient {args.ambient:g} °C. Residuals do not measure absolute sensor accuracy.")
    fig.tight_layout(rect=[0, .08, 1, 1])
    save(fig, out, "03_fit_residuals.png")

    # 5. Compare times and mass change for the original six trials.
    names = [TRIALS[key][0] for key in data]
    colors = [TRIALS[key][1] for key in data]
    x = np.arange(len(names))
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(x, [duration[key] for key in data], color=colors, width=.68)
    for bar in bars[-2:]:
        bar.set_hatch("//")
    ax.bar_label(bars, fmt="%.1f", padding=4)
    ax.set_xticks(x, names, rotation=15, ha="right")
    ax.set(title="Cooling duration from 70°C to 40°C", ylabel="Cooling time (s)")
    ax.set_ylim(0, max(duration.values()) * 1.15)
    ax.grid(axis="y", alpha=.2)
    add_note(fig, "Hatched oil bars use adjusted times. Water trials differ in lid, liquid mass and support.")
    fig.tight_layout(rect=[0, .07, 1, 1])
    save(fig, out, "04_cooling_times.png")

    # The mass sheet specifies whether the lid was weighed before and after.
    mass = weights.loc[list(data), ["Initial liquid (g)", "Final liquid (g)",
                                  "Mass loss (g)", "Mass loss (%)"]].copy()
    mass["Mass loss (%)"] = mass["Mass loss (%)"] * 100  # Excel stores a fraction.
    mass.to_csv(out / "mass_statistics.csv")
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(x, mass["Mass loss (%)"], color=colors, width=.68)
    for bar in bars[-2:]:
        bar.set_hatch("//")
    ax.bar_label(bars, fmt="%.2f%%", padding=4)
    ax.axhline(0, color="#52616A", lw=1)
    ax.set_xticks(x, names, rotation=15, ha="right")
    ax.set(title="Liquid mass loss from weighing records", ylabel="Mass loss (%)")
    ax.set_ylim(-2.8, 28)
    ax.grid(axis="y", alpha=.2)
    add_note(fig, "Oil after-weighing labels are unverified; negative loss indicates apparent mass gain.")
    fig.tight_layout(rect=[0, .08, 1, 1])
    save(fig, out, "05_mass_loss.png")

    # 6. Specific-heat ratio estimates using covered water only.
    estimates = []
    for w in ("with lid", "with lid 2"):
        for o in ("oil 1", "oil 2"):
            estimate, difference = heat_capacity(weights, w, o, duration)
            estimates.append({
                "Water trial": TRIALS[w][0],
                "Oil trial": TRIALS[o][0],
                "Illustrative specific heat (J/kg K)": estimate,
                "Difference from approximate reference (%)": difference,
                "Oil time provenance": "Adjusted; not independently measured",
            })
    estimate_table = pd.DataFrame(estimates)
    estimate_table.to_csv(out / "specific_heat_estimates.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    values = estimate_table["Illustrative specific heat (J/kg K)"]
    lab = (estimate_table["Water trial"] + " / " + estimate_table["Oil trial"]).tolist()
    bars = ax.bar(np.arange(len(lab)), values, color=["#D28624", "#A75C12"] * 2,
                  width=.65, hatch="//")
    ax.axhline(C_OIL_REF, color="#253443", linestyle="--", lw=1.6,
               label=f"Approximate reference: {C_OIL_REF} J/(kg·K)")
    ax.bar_label(bars, fmt="%.0f", padding=5)
    ax.set_xticks(np.arange(len(lab)), lab, rotation=12, ha="right")
    ax.set(title="Illustrative coconut oil specific heat estimates",
           ylabel="Specific heat (J/(kg·K))", ylim=(0, max(values) * 1.19))
    ax.legend(frameon=False, loc="upper left")
    ax.grid(axis="y", alpha=.2)
    add_note(fig, "Calculated from adjusted oil times. Not an experimental accuracy or uncertainty assessment.")
    fig.tight_layout(rect=[0, .08, 1, 1])
    save(fig, out, "06_specific_heat_estimates.png")

    print("\nCOOLING STATISTICS\n", summary.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\nILLUSTRATIVE SPECIFIC HEAT\n", estimate_table.to_string(index=False, float_format=lambda v: f"{v:.2f}"))
    print(f"\nGraphs and tables saved to: {out}")


if __name__ == "__main__":
    main()
