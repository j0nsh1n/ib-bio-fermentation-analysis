import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

SUGARS = ["glucose", "fructose", "sucrose", "maltose", "lactose"]
TRIALS = [1, 2, 3]
DATA_FOLDER = "data"  # expects files named like glucose_trial1.csv

V = (250 - 50) * 1e-6  # headspace: 250 mL flask - 50 mL liquid = 0.0002 m^3
T = 303.15             # 30.0 °C in Kelvin
R = 8.314              # ideal gas constant (J mol^-1 K^-1)

averaged_curves = {}

for sugar in SUGARS:
    plt.figure(figsize=(8, 5))
    all_delta_p = []
    rates_mol_min = []

    for trial in TRIALS:
        filename = f"{DATA_FOLDER}/{sugar}_trial{trial}.csv"
        df = pd.read_csv(
            filename,
            names=["Time_s", "Pressure_Pa", "DeltaP_Pa", "Temp_C"],
            on_bad_lines="skip",
        )
        df = df.apply(pd.to_numeric, errors="coerce").dropna()

        time_s = df["Time_s"].to_numpy()
        pressure = df["Pressure_Pa"].to_numpy()
        arduino_dp = df["DeltaP_Pa"].to_numpy()

        # Recover 30 s baseline taken before logging, then subtract it
        baseline = np.mean(pressure - arduino_dp)
        delta_p = pressure - baseline
        all_delta_p.append(delta_p)

        # Linear fit: Pa/s -> Pa/min -> mol CO2/min
        slope, intercept = np.polyfit(time_s, delta_p, 1)
        predicted = slope * time_s + intercept
        r_squared = 1 - np.sum((delta_p - predicted) ** 2) / np.sum((delta_p - np.mean(delta_p)) ** 2)

        rate_pa_min = slope * 60
        rate_mol_min = (rate_pa_min * V) / (R * T)
        rates_mol_min.append(rate_mol_min)

        print(f"{sugar} trial {trial}: {rate_pa_min:.2f} Pa/min | {rate_mol_min:.3e} mol CO2/min | R^2 = {r_squared:.4f}")

        plt.plot(time_s / 60, delta_p, ".", markersize=3, label=f"Trial {trial}")
        plt.plot(time_s / 60, predicted, "--", label=f"Trial {trial} fit ({rate_pa_min:.1f} Pa/min)")

    # Individual graph for this sugar (all 3 trials)
    plt.title(f"Pressure Change Over Time: {sugar.capitalize()}")
    plt.xlabel("Time (min)")
    plt.ylabel("ΔP (Pa)")
    plt.legend(fontsize=8)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{sugar}_graph.png", dpi=150)
    plt.close()

    # Average the 3 trials for this sugar
    averaged_curves[sugar] = (time_s / 60, np.mean(all_delta_p, axis=0))
    print(f"-> {sugar} mean: {np.mean(rates_mol_min):.3e} ± {np.std(rates_mol_min, ddof=1):.2e} mol CO2/min\n")

# Comparison graph: 5 lines total (each line = average of that sugar's 3 trials)
plt.figure(figsize=(8, 5))
for sugar in SUGARS:
    time_min, mean_dp = averaged_curves[sugar]
    plt.plot(time_min, mean_dp, linewidth=2, label=sugar.capitalize())

plt.title("Average Pressure Change by Sugar Type")
plt.xlabel("Time (min)")
plt.ylabel("Mean ΔP (Pa)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("comparison_graph.png", dpi=150)
plt.close()
