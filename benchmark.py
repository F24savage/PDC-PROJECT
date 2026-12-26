"""Runs all experiments, saves results/results.csv and (if matplotlib is
installed) graphs. Each configuration is run 3 times; the median is reported."""
import csv
import os
import platform
import statistics

from pipeline import run_pipeline
from sequential import run_sequential

REPEATS = 3
ITEMS = {"io": 1000, "cpu": 4000}
THREADS = [1, 2, 4, 8, 16]
BUFFERS = [1, 2, 4, 8, 16, 64]


def measure(mode, experiment, p=0, c=0, b=0):
    n = ITEMS[mode]
    runs = []
    for _ in range(REPEATS):
        r = run_pipeline(n, p, c, b, mode) if p else run_sequential(n, mode)
        assert r["consumed"] == n and r["checksum"] == sum(i * i for i in range(n))
        runs.append(r["time"])
    t = statistics.median(runs)
    return {"mode": mode, "experiment": experiment, "producers": p, "consumers": c,
            "buffer": b, "items": n, "time_s": round(t, 4), "throughput": round(n / t, 1)}


def main():
    os.makedirs("results", exist_ok=True)
    rows = []
    for mode in ("io", "cpu"):
        base = measure(mode, "sequential")
        group = [base]
        group += [measure(mode, "consumers", 4, c, 16) for c in THREADS]
        group += [measure(mode, "producers", p, 4, 16) for p in THREADS]
        group += [measure(mode, "buffer", 4, 8, b) for b in BUFFERS]
        for row in group:
            row["speedup"] = round(base["time_s"] / row["time_s"], 2)
            print(row)
        rows += group

    with open("results/results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with open("results/system_info.txt", "w") as f:
        f.write(f"{platform.platform()}\nPython {platform.python_version()}\n"
                f"Logical CPU cores: {os.cpu_count()}\n")
    plot(rows)


def plot(rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed: CSV saved, graphs skipped.")
        return
    charts = [("consumers", "consumers", "Consumers (4 producers, buffer 16)"),
              ("producers", "producers", "Producers (4 consumers, buffer 16)"),
              ("buffer", "buffer", "Buffer size (4 producers, 8 consumers)")]
    for experiment, key, label in charts:
        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        for ax, mode in zip(axes, ("io", "cpu")):
            data = [r for r in rows if r["mode"] == mode and r["experiment"] == experiment]
            base = next(r for r in rows if r["mode"] == mode and r["experiment"] == "sequential")
            ax.plot([str(r[key]) for r in data], [r["throughput"] for r in data],
                    marker="o", label="pipeline")
            ax.axhline(base["throughput"], ls="--", color="gray", label="sequential")
            ax.set_title(f"{mode.upper()}-bound")
            ax.set_xlabel(label)
            ax.set_ylabel("Throughput (items/s)")
            ax.set_ylim(bottom=0)
            ax.grid(alpha=0.3)
            ax.legend()
        fig.tight_layout()
        fig.savefig(f"results/{experiment}.png", dpi=150)
        plt.close(fig)


if __name__ == "__main__":
    main()
