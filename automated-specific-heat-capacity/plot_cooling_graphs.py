# Experiment 26 - Cooling curve graphs
# Install: pip install pandas matplotlib openpyxl

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# Keep the Excel file in the same folder as this Python file.
folder = Path(__file__).resolve().parent
excel_file = folder / "17220 al eaperiment data(1).xlsx"

# Also support the original workbook filename.
if not excel_file.exists():
    excel_file = folder / "17220 al eaperiment data.xlsx"

# Read all Excel sheets.
data = pd.read_excel(excel_file, sheet_name=None)

# Remove spaces from the beginning and end of sheet names.
data = {name.strip(): df for name, df in data.items()}

# Create the folder for saving graphs.
output_folder = folder / "cooling_graphs"
output_folder.mkdir(exist_ok=True)

# Sheet name, graph label, line color and line style.
water_open = [
    ("without lid 1", "Water without lid 1", "blue", "-"),
    ("without lid 2", "Water without lid 2", "deepskyblue", "-"),
]

water_lid = [
    ("with lid", "Water with lid 1", "green", "-"),
    ("with lid 2", "Water with lid 2", "limegreen", "-"),
]

# The supplied oil time axes were adjusted.
oil = [
    ("oil 1", "Oil 1 (adjusted times)", "red", "--"),
    ("oil 2", "Oil 2 (adjusted times)", "darkorange", "--"),
]


# Function to plot and save a cooling graph.
def plot_graph(datasets, title, filename):

    plt.figure(figsize=(10, 6))

    for sheet, label, color, style in datasets:

        # Use the original values from the Excel file.
        time = data[sheet]["Time_s"]
        temperature = data[sheet]["Temperature_C"]

        plt.plot(
            time,
            temperature,
            label=label,
            color=color,
            linestyle=style,
            linewidth=2
        )

    # Format the graph.
    plt.xlabel("Time (s)", fontsize=12)
    plt.ylabel("Temperature (°C)", fontsize=12)
    plt.title(title, fontsize=15, fontweight="bold")

    plt.xlim(left=0)
    plt.ylim(39, 71)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    # Save the graph as a high-resolution PNG file.
    plt.savefig(output_folder / filename, dpi=300)
    print("Saved:", filename)


# Graph 1 - All six datasets.
plot_graph(
    water_open + water_lid + oil,
    "Cooling Curves of Water and Coconut Oil",
    "01_all_cooling_curves.png"
)

# Graph 2 - Water without lid.
plot_graph(
    water_open,
    "Cooling Curves of Water Without Lid",
    "02_water_without_lid.png"
)

# Graph 3 - Water with lid.
plot_graph(
    water_lid,
    "Cooling Curves of Water With Lid",
    "03_water_with_lid.png"
)

# Graph 4 - All water datasets.
plot_graph(
    water_open + water_lid,
    "Comparison of Water Cooling Curves",
    "04_all_water_curves.png"
)

# Graph 5 - Coconut oil datasets.
plot_graph(
    oil,
    "Cooling Curves of Coconut Oil",
    "05_oil_curves.png"
)

# Display all graphs.
plt.show()
