"""Compare sequential, threaded, and asyncio simulated I/O timings.

All three approaches run the same ten sleep-based tasks and verify the same
ordered results. The sequential version waits for each task; the thread pool
overlaps blocking waits; asyncio overlaps cooperative waits without a
thread per coroutine. Each approach is measured three times and reported as
a median to reduce the influence of a single noisy run. This is an
illustrative local benchmark, not a general performance guarantee; it also
does not include real network variability.

Conceptual time for ten equal 0.25-second waits:

    seconds:    0       .25      .50      .75              2.50
    sequential: |-- 0 --|-- 1 --|-- 2 --| ... |-- 9 --|
    threads:    |-- 0 --|
                |-- 1 --|  all ten waits overlap
                |-- 2 --|  (one pool worker per task)
                |  ...  |
                |-- 9 --|                         ~= .25 s
    asyncio:    |-- 0 --|  ten coroutines suspend at await together
                |-- 1 --|  then resume as their waits complete
                |  ...  |                         ~= .25 s

The concurrent rows are not CPU work running simultaneously: threads block
in sleep and coroutines suspend at await, allowing other work to progress.
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from time import perf_counter
from common import TASKS, io_task, async_io_task, runtime_info


def sequential():
    return [io_task(i) for i in range(TASKS)]


def threaded():
    with ThreadPoolExecutor(max_workers=TASKS) as pool:
        return list(pool.map(io_task, range(TASKS)))


async def concurrent():
    return await asyncio.gather(*(async_io_task(i) for i in range(TASKS)))


if __name__ == "__main__":
    runtime_info()
    for label, run in [
        ("Sequential", sequential),
        ("ThreadPoolExecutor", threaded),
        ("asyncio", lambda: asyncio.run(concurrent())),
    ]:
        samples = []
        for _ in range(3):
            start = perf_counter()
            result = run()
            samples.append(perf_counter() - start)
            assert result == list(range(TASKS))
        print(f"{label:20s} median: {median(samples):.3f} s | "
              f"samples: {[round(s, 3) for s in samples]}")
