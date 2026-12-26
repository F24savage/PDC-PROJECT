"""Sequential baseline: one thread produces and processes items one by one."""
import time

from workload import process_item, produce_item


def run_sequential(items, mode="io"):
    start = time.perf_counter()
    checksum = 0
    for i in range(items):
        checksum += process_item(produce_item(i), mode)
    elapsed = time.perf_counter() - start
    return {"time": elapsed, "throughput": items / elapsed,
            "consumed": items, "checksum": checksum}
