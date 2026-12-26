"""Prints results/results.csv as readable tables. Does not run any benchmark."""
import csv
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "results.csv")
GROUPS = [("consumers", "Consumers", "consumers", "4 producers, buffer 16"),
          ("producers", "Producers", "producers", "4 consumers, buffer 16"),
          ("buffer", "Buffer size", "buffer", "4 producers, 8 consumers")]
LINE = "+-------------+----------+-----------+---------+"


def print_row(label, row):
    print(f"| {label:<11} | {float(row['time_s']):>8.3f} | "
          f"{float(row['throughput']):>9.0f} | {float(row['speedup']):>6.2f}x |")


def main():
    if not os.path.exists(PATH):
        print("results.csv not found. Run: python benchmark.py")
        return
    with open(PATH, newline="") as f:
        rows = list(csv.DictReader(f))
    for mode, name in (("io", "I/O-BOUND"), ("cpu", "CPU-BOUND")):
        base = next(r for r in rows if r["mode"] == mode and r["experiment"] == "sequential")
        for experiment, title, key, fixed in GROUPS:
            print(f"\n{name}: changing {title.lower()} ({fixed})")
            print(LINE)
            print(f"| {title:<11} | Time (s) |   Items/s | Speedup |")
            print(LINE)
            print_row("Sequential", base)
            for r in rows:
                if r["mode"] == mode and r["experiment"] == experiment:
                    print_row(r[key], r)
            print(LINE)


if __name__ == "__main__":
    main()
