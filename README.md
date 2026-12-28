# Automated Specific Heat Capacity Measurement — Experiment 26

![Arduino](https://img.shields.io/badge/Arduino-Embedded%20Systems-00878F?logo=arduino&logoColor=white) ![Python](https://img.shields.io/badge/Python-Data%20Analysis-3776AB?logo=python&logoColor=white)

An academic physics automation project by **Gishani Chamathka — University of Colombo**.

## Overview

This project integrates Arduino-based temperature sensing, automatic fan control and Python-based data acquisition to investigate the specific heat capacity of coconut oil using water as a reference. The system records cooling curves between nominal temperatures of 70 °C and 40 °C and compares covered and uncovered calorimeter configurations.

## Features

- Automatic temperature monitoring using a DS18B20 sensor.
- Temperature-triggered control of a 12 V cooling fan.
- Real-time serial data acquisition, CSV logging and live plotting.
- Offline cooling-curve fitting using Newton's law of cooling.
- Comparison of cooling duration, mass loss and illustrative specific heat estimates.
- Sensor fault handling and automatic fan shutdown.

## Hardware

Arduino-compatible controller (the supplied documentation specifies Arduino Uno), DS18B20 temperature probe, 4.7 kΩ pull-up resistor, 12 V DC fan and external supply, BC547/IRFZ44N driver, calorimeter, aluminium lid, balance, heating equipment and stand.

| Interface | Configuration |
|---|---|
| DS18B20 data | D2 |
| Fan driver | D8 |
| Serial baud rate | 9600 |
| Fan logic | LOW = ON; HIGH = OFF |

Use an external fan supply with a common ground. Verify driver polarity and compatibility with the actual board before operating; do not power the fan directly from a GPIO pin.

## Operating sequence

1. Heat the liquid to approximately 75 °C (arming threshold: 74.5 °C).
2. Wait until the temperature falls to 70 °C or below.
3. Switch on the fan and begin recording elapsed time and temperature.
4. Switch off the fan when the temperature reaches 40 °C or below.
5. Save and analyze the cooling data. Reset the Arduino before another trial.

## Repository structure

```text
Experiment26/
├── Arduino/
│   └── Experiment26_Original.ino
├── collect_data.py
├── analyze_data.py
├── plot_cooling_graphs.py
├── requirements.txt
├── 17220 al eaperiment data.xlsx
├── graphs/
│   ├── 01_cooling_curves.png
│   ├── 02_water_newton_fits.png
│   ├── 03_fit_residuals.png
│   ├── 04_cooling_times.png
│   ├── 05_mass_loss.png
│   ├── 06_specific_heat_estimates.png
│   └── Result CSV files
├── report.docx
├── Experiment_26_Automated_Cooling.mp4
└── README.md
```

## Getting started

### Arduino setup

Install the OneWire and DallasTemperature libraries in Arduino IDE. Open `Arduino/Experiment26_Original.ino` (allow the IDE to create a matching sketch folder if prompted), select the actual board and serial port, and upload. Test sensor readings and fan switching before heating.

### Python setup

From the project directory, install the dependencies:

```bash
python -m pip install -r requirements.txt
```

### Live data collection

Close Arduino Serial Monitor and run the following command before heating:

```bash
python collect_data.py --port COM3 --name water_lid_1
```

Replace `COM3` with your actual serial port. CSV data, raw serial logs and a cooling plot are saved in `recordings/`.

### Offline analysis

```bash
python analyze_data.py
python plot_cooling_graphs.py
```

The analysis uses the included Excel workbook. The default ambient temperature is 25 °C; use an independently measured value if available, for example:

```bash
python analyze_data.py --ambient 24.5
```

## Scientific method

Newton's cooling model:

$$T(t)=T_a+(T_0-T_a)e^{-kt}$$

For equivalent heat-transfer conditions and temperature limits, the comparative cooling-time method estimates the oil specific heat as:

$$c_o=\frac{(m_w c_w+C_{v,w})(t_o/t_w)-C_{v,o}}{m_o}$$

Here, $m$ denotes liquid mass, $c$ specific heat, $C_v$ vessel and lid heat capacity, and $t$ cooling duration. Subscripts $w$ and $o$ refer to water and oil. The analysis assumes a copper vessel and aluminium lid; verify the actual vessel material before interpreting the estimates.

## Results

![Cooling curves](graphs/01_cooling_curves.png)

| Trial | Cooling duration (s) |
|---|---:|
| Water without lid 1 | 475.99 |
| Water without lid 2 | 507.99 |
| Water with lid 1 | 724.99 |
| Water with lid 2 | 675.99 |
| Oil 1 (adjusted time axis) | 405 |
| Oil 2 (adjusted time axis) | 415 |

![Specific heat estimates](graphs/06_specific_heat_estimates.png)

The supplied result table gives illustrative coconut oil specific heat estimates of approximately 2,205–2,458 J/(kg·K), compared with an approximate reference of 2,000 J/(kg·K). These are not independently validated experimental measurements.

## Data provenance and limitations

The original README and analysis scripts identify the oil time axes as adjusted, although the supplied CSV tables label them as measured. Until independently verified, the oil results must be treated as illustrative. Running the analysis regenerates the CSV tables with the adjusted-time labels. Oil after-weighing labels also require verification.

Cooling comparisons depend on consistent vessel geometry, liquid mass, fan position, airflow, probe placement and ambient conditions. RMSE and R² describe model fit, not measurement accuracy or uncertainty. Further controlled trials are needed to validate the specific heat estimates.

## Documentation and demonstration

- [Project report](report.docx)
- [Project demonstration video](Experiment_26_Automated_Cooling.mp4)
- [Cooling statistics](graphs/cooling_statistics.csv)
- [Mass statistics](graphs/mass_statistics.csv)
- [Specific heat estimates](graphs/specific_heat_estimates.csv)

## Technologies

Arduino IDE · C/C++ · Python · NumPy · pandas · SciPy · Matplotlib · openpyxl · pySerial

## Future improvements

- Repeat oil trials with independently recorded timestamps.
- Measure ambient temperature continuously and standardize airflow and vessel geometry.
- Verify mass records, sensor calibration and vessel heat capacity.
- Quantify measurement uncertainty and repeatability.

## Author

**Gishani Chamathka** — Undergraduate, University of Colombo, Sri Lanka.

Academic project in experimental physics, embedded systems and scientific computing.
