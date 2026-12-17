# IB Biology Fermentation Analysis

Python script for processing the pressure data from my IB Biology HL IA on yeast fermentation with different sugars.

## What it does

- Reads CSV pressure logs with the columns `Time_s`, `Pressure_Pa`, `DeltaP_Pa`, `Temp_C`.
- Covers 5 sugars (glucose, fructose, sucrose, maltose, lactose), 3 trials each.
- Recovers the 30 s baseline taken before logging and subtracts it to get the change in pressure.
- Fits a straight line to each trial and calculates the CO2 production rate in Pa/min and in mol CO2/min, using the ideal gas law with a 200 mL headspace at 303.15 K.
- Prints the rates and R^2 for each trial, plus the mean and standard deviation for each sugar.
- Saves one graph per sugar (all 3 trials with their fits) and a `comparison_graph.png` showing the averaged curve for each sugar.

## Input files

Put the CSV files in a `data` folder next to the script, named like this:

```
data/<sugar>_trial<1-3>.csv
```

For example, `data/glucose_trial1.csv`.

## How to run

```
pip install -r requirements.txt
python fermentation_analysis.py
```
