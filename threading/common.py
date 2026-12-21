"""Shared workloads and timing helpers used throughout the examples.

The I/O helpers deliberately return a task ID after simulating a delay;
cpu_task instead performs Python arithmetic. The timed context manager wraps
any block and reports its elapsed duration:

    caller:   enter timed(label) -> run workload -> exit timed(label)
    timed:    record start       -> yield control -> print elapsed duration
"""
import asyncio
import os
import sys
import time
from contextlib import contextmanager

TASKS = 10
DELAY = 0.25
CPU_TASKS = 4
CPU_ITERATIONS = 1_500_000


def io_task(task_id: int, delay: float = DELAY) -> int:
    """Simulate blocking network I/O without external services.

    caller -> sleep(delay) [thread is blocked] -> return task_id
    """
    time.sleep(delay)
    return task_id


async def async_io_task(task_id: int, delay: float = DELAY) -> int:
    """Simulate non-blocking network I/O.

    coroutine -> await sleep(delay) [event loop runs other tasks] -> return ID
    """
    await asyncio.sleep(delay)
    return task_id


def cpu_task(iterations: int = CPU_ITERATIONS) -> int:
    """Pure Python CPU-bound work; no network or sleep.

    total = 0 -> repeat arithmetic ``iterations`` times -> return total
    """
    total = 0
    for i in range(iterations):
        total += (i * i) % 97
    return total


@contextmanager
def timed(label: str):
    # perf_counter is monotonic and high-resolution, so wall-clock adjustments
    # cannot skew elapsed-time measurements as they can with time.time().
    # Example: start = perf_counter(); work(); elapsed = perf_counter() - start
    # measures a duration. time.time() is a wall clock and may jump if the
    # system clock is corrected, which can distort elapsed-time calculations.
    start = time.perf_counter()
    try:
        # @contextmanager runs this generator up to yield on entry, lets the
        # with-block execute, then resumes it for cleanup. The single yield
        # marks where that with-block runs.
        # Example: with timed("demo"): do_work()
        # runs do_work() exactly where this yield pauses the generator.
        yield
    finally:
        print(f"{label}: {time.perf_counter() - start:.3f} s")


def runtime_info():
    print(f"Python {sys.version.split()[0]} | logical CPUs: {os.cpu_count()}")
    gil_enabled = getattr(sys, "_is_gil_enabled", None)
    if gil_enabled is not None:
        print(f"GIL enabled: {gil_enabled()}")
