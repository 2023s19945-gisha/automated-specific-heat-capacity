"""Collect Arduino serial readings and draw a live cooling curve."""
import argparse
import csv
from datetime import datetime
from pathlib import Path
import math

import matplotlib.pyplot as plt


def parse_reading(line):
    """Return (elapsed seconds, temperature) for valid CSV lines."""
    try:
        t, temp = map(float, line.split(","))
        if math.isfinite(t) and math.isfinite(temp) and t >= 0 and -55 <= temp <= 125:
            return t, temp
    except ValueError:
        pass
    return None


def main():
    import serial

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default="COM3", help="Arduino port, e.g. COM5")
    parser.add_argument("--name", default="water_lid_1", help="Name of the trial")
    args = parser.parse_args()

    # A unique filename prevents overwriting a previous experiment.
    folder = Path(__file__).resolve().parent / "recordings"
    folder.mkdir(exist_ok=True)
    stem = f"{Path(args.name).name}_{datetime.now():%Y%m%d_%H%M%S_%f}"
    csv_path = folder / f"{stem}.csv"
    log_path = folder / f"{stem}_serial.txt"

    times, temperatures = [], []
    completed = False
    recording = False

    plt.ion()
    fig, ax = plt.subplots(figsize=(8, 5))
    curve, = ax.plot([], [], color="tab:blue", lw=2)
    ax.set(xlabel="Time (s)", ylabel="Temperature (°C)",
           title=f"Live cooling curve: {args.name}")
    ax.grid(alpha=0.25)

    print("Close Arduino Serial Monitor before running this program.")
    print("Opening serial can reset the Uno. Start heating only after connection.")

    # Open CSV, raw log and serial port together; flush every sample.
    with serial.Serial(args.port, 9600, timeout=0.2) as board, \
            csv_path.open("x", newline="", encoding="utf-8") as data_file, \
            log_path.open("x", encoding="utf-8") as raw_file:
        writer = csv.writer(data_file)
        writer.writerow(["Time_s", "Temperature_C"])
        data_file.flush()

        try:
            pending = b""
            while True:
                pending += board.read_until(b"\n")
                if pending.endswith(b"\n"):
                    # Wait for the full serial line even if a read times out.
                    line = pending.decode("utf-8", errors="replace").strip()
                    pending = b""
                    raw_file.write(line + "\n")
                    raw_file.flush()
                    print(line)

                    if line == "Time_s,Temperature_C":
                        if recording:
                            print("Unexpected Arduino restart. Saving partial run.")
                            break
                        recording = True

                    elif line == "Experiment completed":
                        completed = recording and bool(times)
                        break

                    elif line.startswith("Sensor error"):
                        print("Experiment aborted by Arduino.")
                        break

                    elif recording and line == "Heat liquid to 75 C":
                        print("Arduino reset during recording. Saving partial run.")
                        break

                    elif recording:
                        reading = parse_reading(line)
                        if reading is not None:
                            t, T = reading
                            if times and t <= times[-1]:
                                print("Timestamp did not increase. Stopping to protect data.")
                                break
                            writer.writerow([t, T])
                            data_file.flush()
                            times.append(t)
                            temperatures.append(T)
                            if plt.fignum_exists(fig.number):
                                curve.set_data(times, temperatures)
                                ax.relim()
                                ax.autoscale_view()

                if plt.fignum_exists(fig.number):
                    plt.pause(0.01)

        except KeyboardInterrupt:
            print("Collection interrupted; partial data saved.")

    if times:
        # The CSV retains the untouched actual fan-on / fan-off samples.
        ax.set_title(f"{args.name}: {'complete' if completed else 'partial'} run")
        fig.savefig(folder / f"{stem}.png", dpi=180, bbox_inches="tight")
    print(f"Data: {csv_path}")
    print(f"Original serial text: {log_path}")
    print("Complete" if completed else "Incomplete run; do not treat as complete.")
    plt.ioff()
    if plt.fignum_exists(fig.number):
        plt.show()


if __name__ == "__main__":
    main()
