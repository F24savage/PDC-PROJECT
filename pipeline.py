"""Multi-threaded producer-consumer pipeline."""
import threading
import time

from bounded_buffer import BoundedBuffer, BufferClosed
from workload import process_item, produce_item


def run_pipeline(items, producers, consumers, capacity, mode="io", verbose=False):
    if producers < 1 or consumers < 1 or items < 0:
        raise ValueError("need producers >= 1, consumers >= 1, items >= 0")
    buffer = BoundedBuffer(capacity)
    # Each consumer writes only to its own slot, so these need no lock.
    counts = [0] * consumers
    sums = [0] * consumers
    errors = []
    print_lock = threading.Lock()

    def log(message):
        if verbose:
            with print_lock:
                print(message)

    def producer(pid):
        try:
            # Producer pid makes ids pid, pid+P, pid+2P, ... (no overlap)
            for item_id in range(pid, items, producers):
                item = produce_item(item_id)
                buffer.put(item)
                log(f"Producer {pid + 1} put item {item}  (buffer={len(buffer)}/{capacity})")
        except BufferClosed:
            pass                       # another thread failed and closed the buffer
        except Exception as exc:
            errors.append(exc)
            buffer.close()

    def consumer(cid):
        try:
            while True:
                item = buffer.get()
                sums[cid] += process_item(item, mode)   # done outside the lock
                counts[cid] += 1
                log(f"    Consumer {cid + 1} processed item {item}")
        except BufferClosed:
            pass                       # normal exit
        except Exception as exc:
            errors.append(exc)
            buffer.close()

    producer_threads = [threading.Thread(target=producer, args=(i,)) for i in range(producers)]
    consumer_threads = [threading.Thread(target=consumer, args=(i,)) for i in range(consumers)]

    start = time.perf_counter()
    for t in producer_threads + consumer_threads:
        t.start()
    for t in producer_threads:
        t.join()
    buffer.close()                     # all producers are done
    for t in consumer_threads:
        t.join()
    elapsed = time.perf_counter() - start

    if errors:
        raise errors[0]
    return {"time": elapsed, "throughput": items / elapsed,
            "consumed": sum(counts), "checksum": sum(sums),
            "per_consumer": counts, "max_buffer": buffer.max_size,
            "producer_waits": buffer.producer_waits,
            "consumer_waits": buffer.consumer_waits}
