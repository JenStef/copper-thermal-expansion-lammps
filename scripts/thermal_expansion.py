#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import linregress
from pathlib import Path

# --------------------------------
# Global plot style
# --------------------------------
plt.rcParams.update({
    "font.size": 8,
    "axes.labelsize": 10,
    "axes.titlesize": 12,
    "legend.fontsize": 8,
    "figure.figsize": (6.5, 4),
    "lines.linewidth": 2,
})

# -----------------------------
# 1. User settings
# -----------------------------
csv_files = [
    "cu_300K.csv",
    "cu_650K.csv",
    "cu_1300K.csv",
]

block_size = 100_000
consecutive_blocks = 3

temp_slope_threshold = 1e-5
pressure_slope_threshold = 1e-4
volume_slope_threshold = 1e-6

alpha_exp = 17e-6      # linear CTE for Cu, 1/K
beta_exp = 3 * alpha_exp # volumetric CTE for cubic material

output_dir = Path("thermal_expansion_plots")
output_dir.mkdir(exist_ok=True)

# -----------------------------
# 2. Helper functions
# -----------------------------
def read_lammps_csv(filename):
    df = pd.read_csv(filename)
    df.columns = df.columns.str.strip().str.lower()

    required = ["step", "temperature", "pressure", "volume"]
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(
            f"{filename} is missing columns: {missing}. "
            f"Detected columns: {df.columns.tolist()}"
        )

    for col in required:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=required)
    df = df.sort_values("step")

    return df


def find_equilibration_block_average(
    df,
    block_size=100_000,
    temp_slope_threshold=1e-5,
    pressure_slope_threshold=1e-4,
    volume_slope_threshold=1e-6,
    consecutive_blocks=3,
    use_pressure_in_criterion=False
):
    step_min = df["step"].min()
    step_max = df["step"].max()

    bins = np.arange(step_min, step_max + block_size, block_size)

    df = df.copy()
    df["block"] = pd.cut(df["step"], bins=bins, labels=False, include_lowest=True)

    blocks = df.groupby("block").agg(
        step_mid=("step", "mean"),
        temp_mean=("temperature", "mean"),
        pressure_mean=("pressure", "mean"),
        volume_mean=("volume", "mean"),
        temp_std=("temperature", "std"),
        pressure_std=("pressure", "std"),
        volume_std=("volume", "std"),
        n=("step", "count")
    ).dropna().reset_index(drop=True)

    for i in range(0, len(blocks) - consecutive_blocks + 1):
        window = blocks.iloc[i:i + consecutive_blocks]

        temp_fit = linregress(window["step_mid"], window["temp_mean"])
        press_fit = linregress(window["step_mid"], window["pressure_mean"])
        vol_fit = linregress(window["step_mid"], window["volume_mean"])

        if use_pressure_in_criterion:
            stable = (
                abs(temp_fit.slope) < temp_slope_threshold and
                abs(press_fit.slope) < pressure_slope_threshold and
                abs(vol_fit.slope) < volume_slope_threshold
            )
        else:
            stable = (
                abs(temp_fit.slope) < temp_slope_threshold and
                abs(vol_fit.slope) < volume_slope_threshold
            )

        if stable:
            equilibration_step = window["step_mid"].iloc[0]
            return equilibration_step, blocks

    return None, blocks


def diagnose_block_slopes(blocks, consecutive_blocks=3):
    rows = []

    for i in range(0, len(blocks) - consecutive_blocks + 1):
        window = blocks.iloc[i:i + consecutive_blocks]

        temp_fit = linregress(window["step_mid"], window["temp_mean"])
        press_fit = linregress(window["step_mid"], window["pressure_mean"])
        vol_fit = linregress(window["step_mid"], window["volume_mean"])

        rows.append({
            "start_step": window["step_mid"].iloc[0],
            "end_step": window["step_mid"].iloc[-1],
            "temp_slope": temp_fit.slope,
            "pressure_slope": press_fit.slope,
            "volume_slope": vol_fit.slope,
            "abs_temp_slope": abs(temp_fit.slope),
            "abs_pressure_slope": abs(press_fit.slope),
            "abs_volume_slope": abs(vol_fit.slope),
        })

    return pd.DataFrame(rows)


def plot_raw_quantity(df, filename, quantity, ylabel, equilibration_step):
    fig, ax = plt.subplots()

    if quantity == "temperature":
        color = "tab:red"
    elif quantity == "pressure":
        color = "tab:blue"
    elif quantity == "volume":
        color = "tab:green"
    else:
        color = None
    ax.plot(df["step"], df[quantity], color = color)
    #ax.plot(df["step"], df[quantity])
    if equilibration_step is not None:
        ax.axvline(equilibration_step, linestyle="--", linewidth=1,
                   label="Equilibration cutoff")

    ax.set_xlabel("Step")
    ax.set_ylabel(ylabel)
    ax.set_title(f"{ylabel} vs Step: {Path(filename).stem}")
    ax.grid(True, linestyle="--", alpha=0.6)

    if equilibration_step is not None:
        ax.legend()

    plt.tight_layout()
    plt.savefig(output_dir / f"{Path(filename).stem}_{quantity}_vs_step.png", dpi=300)
    plt.show()


def plot_block_quantity(blocks, filename, quantity, ylabel, equilibration_step):
    fig, ax = plt.subplots()

    if quantity == "temp_mean":
        color = "tab:red"
    elif quantity == "pressure_mean":
        color = "tab:blue"
    elif quantity == "volume_mean":
        color = "tab:green"
    else:
        color = None

    ax.plot(blocks["step_mid"], blocks[quantity], "o-", color = color)
    #ax.plot(blocks["step_mid"], blocks[quantity], "o-")
    if equilibration_step is not None:
        ax.axvline(equilibration_step, linestyle="--", linewidth=1,
                   label="Equilibration cutoff")

    ax.set_xlabel("Step")
    ax.set_ylabel(ylabel)
    ax.set_title(f"Block-Averaged {ylabel} vs Step: {Path(filename).stem}")
    ax.grid(True, linestyle="--", alpha=0.6)

    if equilibration_step is not None:
        ax.legend()

    plt.tight_layout()
    plt.savefig(output_dir / f"{Path(filename).stem}_block_{quantity}_vs_step.png", dpi=300)
    plt.show()


# -----------------------------
# 3. Process each CSV file
# -----------------------------
summary_rows = []

for filename in csv_files:
    print("\n" + "=" * 70)
    print(f"Processing file: {filename}")
    print("=" * 70)

    df = read_lammps_csv(filename)

    equilibration_step, blocks = find_equilibration_block_average(
        df,
        block_size=block_size,
        temp_slope_threshold=temp_slope_threshold,
        pressure_slope_threshold=pressure_slope_threshold,
        volume_slope_threshold=volume_slope_threshold,
        consecutive_blocks=consecutive_blocks,
        use_pressure_in_criterion=False
    )

    # Diagnose slopes
    slope_table = diagnose_block_slopes(
        blocks,
        consecutive_blocks=consecutive_blocks
    )

    slope_output_name = output_dir / f"{Path(filename).stem}_block_slope_diagnostics.csv"
    slope_table.to_csv(slope_output_name, index=False)

    print("\nBlock slope diagnostics preview:")
    print(slope_table.head())

    print("\nSummary of slope magnitudes:")
    print(slope_table[[
        "abs_temp_slope",
        "abs_pressure_slope",
        "abs_volume_slope"
    ]].describe())

    print(f"\nSlope diagnostics saved as: {slope_output_name}")

    if equilibration_step is None:
        print("\nWARNING: Automatic equilibration was not found.")
        print("Using the second half of the simulation as equilibrated data.")
        equilibration_step = df["step"].iloc[len(df) // 2]

    print(f"\nEstimated equilibration step: {equilibration_step:.0f}")

    # Raw plots
    plot_raw_quantity(df, filename, "temperature", "Temperature (K)", equilibration_step)
    plot_raw_quantity(df, filename, "pressure", "Pressure (bar)", equilibration_step)
    plot_raw_quantity(df, filename, "volume", "Volume ($\\AA^3$)", equilibration_step)

    # Block-average plots
    plot_block_quantity(blocks, filename, "temp_mean", "Temperature (K)", equilibration_step)
    plot_block_quantity(blocks, filename, "pressure_mean", "Pressure (bar)", equilibration_step)
    plot_block_quantity(blocks, filename, "volume_mean", "Volume ($\\AA^3$)", equilibration_step)

    # Equilibrated data
    eq = df[df["step"] >= equilibration_step].copy()

    avg_temp = eq["temperature"].mean()
    std_temp = eq["temperature"].std()

    avg_press = eq["pressure"].mean()
    std_press = eq["pressure"].std()

    avg_vol = eq["volume"].mean()
    std_vol = eq["volume"].std()

    print("\nEquilibrated averages:")
    print(f"  T = {avg_temp:.3f} ± {std_temp:.3f} K")
    print(f"  P = {avg_press:.3f} ± {std_press:.3f} bar")
    print(f"  V = {avg_vol:.3f} ± {std_vol:.3f} Angstroms^3")

    summary_rows.append({
        "file": filename,
        "equilibration_step": equilibration_step,
        "avg_temperature_K": avg_temp,
        "std_temperature_K": std_temp,
        "avg_pressure": avg_press,
        "std_pressure": std_press,
        "avg_volume": avg_vol,
        "std_volume": std_vol,
        "n_equilibrated_points": len(eq)
    })

# -----------------------------
# 4. Summary table
# -----------------------------
summary = pd.DataFrame(summary_rows)
summary = summary.sort_values("avg_temperature_K")

summary.to_csv("equilibrated_volume_summary.csv", index=False)

print("\n" + "=" * 70)
print("EQUILIBRATED SUMMARY TABLE")
print("=" * 70)
print(summary)
print("=" * 70)

# -----------------------------
# 5. Volume vs Temperature fit
# -----------------------------
T = summary["avg_temperature_K"].to_numpy()
V = summary["avg_volume"].to_numpy()
V_err = summary["std_volume"].to_numpy()

fit = linregress(T, V)

dVdT = fit.slope
#V0 = np.mean(V)
idx_min_T = np.argmin(T)
V0 = V[np.argmin(T)]

beta = dVdT / V0
alpha = beta / 3

percent_error_alpha = abs(alpha - alpha_exp) / alpha_exp * 100
percent_error_beta = abs(beta - beta_exp) / beta_exp * 100

T_fit = np.linspace(np.min(T), np.max(T), 200)
V_fit = fit.intercept + fit.slope * T_fit

print("\n" + "=" * 70)
print("THERMAL EXPANSION RESULTS")
print("=" * 70)
print(f"dV/dT                         = {dVdT:.6e} Angstroms^3 / K")
print(f"Average volume V0             = {V0:.6f} Angstroms^3")
# print(f"Volumetric coefficient beta   = {beta:.6e} 1/K")
print(f"Volumetric coefficient beta   = {beta * 1e6:.3f} x 10^-6 /K")
# print(f"Linear coefficient alpha      = {alpha:.6e} 1/K")
print(f"Linear coefficient alpha      = {alpha * 1e6:.3f} x 10^-6 /K")
#print(f"Experimental alpha            = {alpha_exp:.6e} 1/K")
#print(f"Percent error alpha           = {percent_error_alpha:.3f}%")
#print(f"Percent error beta            = {percent_error_beta:.3f}%")
print(f"R^2 for V(T) fit              = {fit.rvalue**2:.6f}")
#print("Minimum temperature value=", T[idx_min_T])
print("=" * 70)

# -----------------------------
# 6. Final V(T) plot
# -----------------------------
fig, ax = plt.subplots()

ax.errorbar(
    T, V, yerr=V_err,
    fmt="o",
    capsize=3,
    label="Equilibrated averages"
)

ax.plot(
    T_fit, V_fit,
    "-",
    label=f"Linear fit: α = {alpha * 1e6:.2f} × 10⁻⁶ K⁻¹"
)

ax.set_xlabel("Temperature (K)")
ax.set_ylabel("Average Volume ($\\AA^3$)")
ax.set_title("Copper Volume vs Temperature")

ax.grid(True, linestyle="--", alpha=0.6)
ax.legend()

plt.tight_layout()
plt.savefig("volume_vs_temperature_copper.png", dpi=300)
plt.show()

print("\nPlot saved as: volume_vs_temperature_copper.png")
print("Summary saved as: equilibrated_volume_summary.csv")


# In[ ]:




