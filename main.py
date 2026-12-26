"""Command-line entry point.  Examples:
    python main.py --demo
    python main.py -p 4 -c 8 -b 16 -n 1000 --mode io
"""
import argparse

from pipeline import run_pipeline
from sequential import run_sequential


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def main():
    ap = argparse.ArgumentParser(description="Producer-consumer pipeline")
    ap.add_argument("-p", "--producers", type=positive, default=4)
    ap.add_argument("-c", "--consumers", type=positive, default=4)
    ap.add_argument("-b", "--buffer", type=positive, default=10)
    ap.add_argument("-n", "--items", type=positive, default=500)
    ap.add_argument("--mode", choices=["io", "cpu"], default="io")
    ap.add_argument("--demo", action="store_true", help="small run with a live log")
    args = ap.parse_args()

    if args.demo:
        args.producers, args.consumers, args.buffer, args.items = 3, 2, 3, 12

    seq = run_sequential(args.items, args.mode)
    par = run_pipeline(args.items, args.producers, args.consumers,
                       args.buffer, args.mode, verbose=args.demo)
    ok = par["consumed"] == args.items and par["checksum"] == seq["checksum"]

    print(f"\nItems={args.items} Producers={args.producers} "
          f"Consumers={args.consumers} Buffer={args.buffer} Mode={args.mode}")
    print(f"Sequential : {seq['time']:.4f} s  {seq['throughput']:10.1f} items/s")
    print(f"Pipeline   : {par['time']:.4f} s  {par['throughput']:10.1f} items/s")
    print(f"Speedup    : {seq['time'] / par['time']:.2f}x")
    print(f"Items per consumer : {par['per_consumer']}")
    print(f"Max buffer size    : {par['max_buffer']} (limit {args.buffer})")
    print(f"Waits (full/empty) : {par['producer_waits']} / {par['consumer_waits']}")
    print(f"Correctness check  : {'PASSED' if ok else 'FAILED'}")


if __name__ == "__main__":
    main()
