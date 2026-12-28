# Experiment 26: Automated Cooling Method

**Specific heat capacity of coconut oil using water as a reference**

This project uses Arduino to automatically control cooling and record
temperature against elapsed time. Python saves and analyzes the data.

## 1. Project files

| File / folder | Purpose |
|---|---|
| `Arduino/Experiment26/Experiment26.ino` | Arduino fan control and temperature acquisition |
| `collect_data.py` | Live data recording and plotting |
| `analyze_data.py` | Analysis of cooling curves, mass loss and specific heat |
| `17220 al eaperiment data.xlsx` | Latest supplied workbook, included under the filename expected by the analysis code |
| `graphs/` | Six graphs and three result CSV files |
| `requirements.txt` | Required Python libraries |

## 2. Apparatus and Arduino setup

- Arduino Uno
- DS18B20 waterproof temperature probe
- 4.7 kΩ pull-up resistor on the sensor data line
- 12 V DC fan and external DC supply
- IRFZ44N MOSFET, BC547 transistor and associated driver components
- Calorimeter, aluminium lid, balance, heating equipment and stand

**Pin configuration**

| Connection | Setting |
|---|---|
| Temperature sensor data | D2 |
| Fan driver control | D8 |
| Serial communication | 9600 baud |
| Fan logic | LOW = ON; HIGH = OFF |

The code assumes the final active-low BC547/IRFZ44N driver, not a direct
MOSFET gate connection. Verify the polarity before heating. The fan is powered
from its external supply, not the Arduino digital pin, with a common ground.
The driver may briefly activate on Arduino reset until setup() runs.

**Upload the sketch**

1. Open the Arduino sketch in Arduino IDE.
2. Install **OneWire** and **DallasTemperature** using Library Manager.
3. Select **Arduino Uno** and the correct COM port.
4. Upload the sketch. Test fan switching and temperature sensing before heating.

## 3. Run an experiment

### Install Python packages

Extract the ZIP. Open Command Prompt inside the extracted Experiment26 folder:

```bash
python -m pip install -r requirements.txt
```

### Start data collection

Close Arduino Serial Monitor before opening the Python program.

```bash
python collect_data.py --port COM3 --name water_lid_1
```

Change COM3 to your Arduino COM port and choose a unique trial name.
Connect Python **before heating**, because opening the serial port can reset
the Uno.

### Automatic cooling sequence

| Stage | Operation |
|---|---|
| Heat liquid to about 75°C | Arduino arms at 74.5°C |
| Temperature decreases to 70°C or below | Fan switches ON and logging starts |
| Cooling continues | Record actual elapsed time and temperature about every second |
| Temperature reaches 40°C or below | Fan switches OFF and recording ends |

Results are saved in the automatically created `recordings/` folder:

- CSV file containing elapsed time and temperature.
- Original serial output text file.
- PNG graph of the cooling curve.

The fan remains under Arduino control if Python is closed. A sensor fault turns
the fan off. Reset the Arduino before the next run; retain incomplete runs
separately. Actual threshold readings need not be exactly 70.00 or 40.00°C.

## 4. Analyze the included datasets

From the Experiment26 folder, run:

```bash
python analyze_data.py
```

No Arduino connection is required for offline analysis. The program reads
the supplied Excel file without changing it, and saves the following to
`graphs/`:

1. **01_cooling_curves.png** — Temperature vs. time for all six datasets.
2. **02_water_newton_fits.png** — Water cooling curves and model fits.
3. **03_fit_residuals.png** — Differences between recorded/supplied and fitted temperatures.
4. **04_cooling_times.png** — Comparison of cooling duration.
5. **05_mass_loss.png** — Percentage liquid mass loss.
6. **06_specific_heat_estimates.png** — Illustrative coconut oil specific heat estimates.

CSV results: cooling_statistics.csv, mass_statistics.csv,
specific_heat_estimates.csv.

By default the cooling model assumes an ambient temperature of 25°C.
If an independently measured ambient temperature is available, specify it:

```bash
python analyze_data.py --ambient 24.5
```

## 5. Calculation method

Newton's law model:

    T(t) = Ta + (T0 - Ta) exp(-k t)

For matching cooling geometries, temperature limits and heat-transfer
conductance:

    C_water = m_water × c_water + C_vessel_water

    c_oil = [C_water × (t_oil / t_water) - C_vessel_oil] / m_oil

    C_vessel = m_copper × c_copper + m_lid × c_aluminium

Use masses in kg and specific heat in J/(kg·K). Reference values:
water 4180, copper 385, aluminium 900 and coconut oil approximately 2000.

RMSE and R² measure model fit, not absolute temperature sensor accuracy.
Percentage differences from the oil reference do not quantify uncertainty.

## 6. Data and experimental limitations

The four water datasets contain recorded cooling times. Oil 1 and Oil 2
contain adjusted time axes (405 s and 415 s); they are included for
illustrative calculations, not independent validation. The latest supplied
workbook has identical cell values to the preceding workbook. Check the oil
after-weighing labels in the weight sheet.

Maintain the same suspension, lid geometry, fan position, fan speed,
stirring and probe position for comparable water and oil experiments.
Measure ambient temperature and avoid direct air-conditioning drafts.

The offline analysis was executed and the Arduino logic and serial collector
passed simulated tests. Real hardware, circuit polarity and COM port
operation must be checked before use.
