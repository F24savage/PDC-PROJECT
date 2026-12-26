"""The work done per item. Both the baseline and the pipeline use these."""
import time

IO_DELAY = 0.002      # seconds: simulates a disk or network wait
CPU_LOOPS = 2000      # pure Python arithmetic


def produce_item(item_id):
    return item_id


def process_item(item, mode):
    if mode == "io":
        time.sleep(IO_DELAY)           # the GIL is released while sleeping
    elif mode == "cpu":
        total = 0
        for i in range(CPU_LOOPS):     # the GIL is held while computing
            total += i * i
    else:
        raise ValueError(f"unknown mode: {mode}")
    return item * item
