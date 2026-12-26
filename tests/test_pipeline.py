import os
import sys
import threading
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pipeline
from bounded_buffer import BoundedBuffer, BufferClosed


class BufferTests(unittest.TestCase):
    def test_fifo_order(self):
        b = BoundedBuffer(3)
        for x in (1, 2, 3):
            b.put(x)
        self.assertEqual([b.get(), b.get(), b.get()], [1, 2, 3])

    def test_put_blocks_when_full(self):
        b = BoundedBuffer(1)
        b.put(1)
        t = threading.Thread(target=b.put, args=(2,), daemon=True)
        t.start()
        t.join(0.2)
        self.assertTrue(t.is_alive())      # blocked: no overflow
        self.assertEqual(b.get(), 1)
        t.join(2)
        self.assertFalse(t.is_alive())
        self.assertEqual(b.get(), 2)

    def test_close_wakes_waiting_consumer(self):
        b = BoundedBuffer(1)
        result = []

        def take():
            try:
                b.get()
            except BufferClosed:
                result.append("closed")

        t = threading.Thread(target=take, daemon=True)
        t.start()
        t.join(0.2)
        self.assertTrue(t.is_alive())      # blocked: no underflow
        b.close()
        t.join(2)
        self.assertEqual(result, ["closed"])

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            BoundedBuffer(0)


class PipelineTests(unittest.TestCase):
    def test_every_item_processed_exactly_once(self):
        for p, c, size in [(1, 1, 1), (8, 1, 1), (1, 8, 1), (4, 4, 5), (16, 16, 2)]:
            seen = []

            def record(item, mode):
                seen.append(item)
                return item

            with mock.patch.object(pipeline, "process_item", record):
                r = pipeline.run_pipeline(1000, p, c, size)
            self.assertEqual(sorted(seen), list(range(1000)), (p, c, size))
            self.assertLessEqual(r["max_buffer"], size)

    def test_zero_items(self):
        self.assertEqual(pipeline.run_pipeline(0, 2, 2, 2)["consumed"], 0)

    def test_consumer_error_does_not_deadlock(self):
        def fail(item, mode):
            raise RuntimeError("boom")

        with mock.patch.object(pipeline, "process_item", fail):
            with self.assertRaises(RuntimeError):
                pipeline.run_pipeline(100, 4, 2, 1)


if __name__ == "__main__":
    unittest.main()
