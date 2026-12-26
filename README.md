# Producer-Consumer Pipeline with Bounded Buffer
BSIT Semester 5, Parallel & Distributed Systems term project

| Member | Roll No. |
|---|---|
| Hafiz Muhammad Ahmad | BITF24A020 |
| Abdullah Latif | BITF24A022 |
| Muhammad Ahmad | BITF24A044 |
| Muhammad Shahroz Ansari | BITF24A050 |

## Requirements
Python 3.8+. The program uses only the standard library. matplotlib is needed
only for graphs: `pip install -r requirements.txt`

## Run (on Windows use `python`, on Linux `python3`)
    python main.py --demo                        # live log, good for the viva
    python main.py -p 4 -c 8 -b 16 -n 1000       # I/O-bound run
    python main.py -p 4 -c 8 -n 4000 --mode cpu  # CPU-bound run
    python -m unittest discover -s tests         # tests
    python benchmark.py                          # CSV and graphs in results/

## Files
| File | Purpose |
|---|---|
| bounded_buffer.py | Buffer with one lock and two condition variables |
| workload.py | Work done per item (simulated I/O or CPU) |
| sequential.py | Sequential baseline |
| pipeline.py | Producer and consumer threads |
| main.py | Command-line program |
| benchmark.py | Experiments and graphs |
| tests/ | 7 unit tests |
