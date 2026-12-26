# Producer-Consumer Pipeline: Final Report

BSIT Semester 5, Parallel & Distributed Systems term project

| Member | Roll No. |
|---|---|
| Hafiz Muhammad Ahmad | BITF24A020 |
| Abdullah Latif | BITF24A022 |
| Muhammad Ahmad | BITF24A044 |
| Muhammad Shahroz Ansari | BITF24A050 |

## 1. Problem
Several producer threads and several consumer threads share a fixed-size buffer.
Without synchronization this causes race conditions, overflow and underflow.

## 2. Architecture

    Producer 1..N  -->  [ Bounded Buffer: lock + not_full + not_empty ]  -->  Consumer 1..M

- **Mutual exclusion:** one lock guards the buffer and its statistics.
- **Overflow:** a producer waits on `not_full` while the buffer is full.
- **Underflow:** a consumer waits on `not_empty` while the buffer is empty.
- Waits are inside `while` loops, so a woken thread re-checks the condition.
- Items are processed outside the lock, so consumers can work concurrently.

## 3. Deadlock avoidance
- There is only one lock, so a circular wait between locks cannot happen.
- `wait()` releases the lock while the thread sleeps.
- After all producers finish, `close()` calls `notify_all()`. Consumers drain
  the remaining items and then exit.
- If a thread raises an error it closes the buffer, so the others do not hang.

## 4. Method
Each configuration was run 3 times and the median time reported. Throughput =
items / time. Speedup = sequential time / pipeline time. Every run checks the
item count and a checksum. Two workloads: I/O-bound (2 ms sleep per item, 1000
items) and CPU-bound (pure Python loop, 4000 items).

Test machine: Windows, Python 3.15. CPU details are in `results/system_info.txt`.

## 5. Results

**I/O-bound: consumers (4 producers, buffer 16)**

| Consumers | Time (s) | Items/s | Speedup |
|---|---|---|---|
| Sequential | 2.617 | 382 | 1.00 |
| 1 | 2.653 | 377 | 0.99 |
| 2 | 1.300 | 770 | 2.01 |
| 4 | 0.621 | 1610 | 4.21 |
| 8 | 0.317 | 3151 | 8.25 |
| 16 | 0.159 | 6285 | 16.45 |

**CPU-bound: consumers (4 producers, buffer 16)**

| Consumers | Time (s) | Items/s | Speedup |
|---|---|---|---|
| Sequential | 0.164 | 24347 | 1.00 |
| 1 | 0.174 | 23001 | 0.94 |
| 2 | 0.181 | 22142 | 0.91 |
| 4 | 0.179 | 22341 | 0.92 |
| 8 | 0.217 | 18464 | 0.76 |
| 16 | 0.206 | 19453 | 0.80 |

![consumers](results/consumers.png)
![producers](results/producers.png)
![buffer](results/buffer.png)

## 6. Analysis
- **I/O-bound:** speedup grows almost linearly with consumers (16.45x with 16),
  because a sleeping thread releases the Global Interpreter Lock (GIL). Values
  slightly above the ideal are likely due to variation in sleep timing.
- **Producers:** with I/O work, adding producers changes little (about 4.1x with
  4 consumers) because the consumers are the bottleneck.
- **CPU-bound:** the pipeline was always slower than the baseline (speedup 0.51x
  to 0.94x). The GIL lets only one thread execute Python bytecode at a time, and
  locking and thread switching add overhead. These runs are very short, so
  individual values vary.
- **Buffer size:** little effect for I/O work (0.30 to 0.31 s). For CPU work,
  buffers of 1 to 4 took 0.24 to 0.32 s against about 0.18 s for 16 and 64,
  likely due to more frequent blocking and waking.

## 7. Conclusion
Every benchmark run passed the item count and checksum checks and finished
without deadlock. Python threads suit I/O-bound pipelines but did not help
CPU-bound work. `multiprocessing` would be the next step (not implemented here).
