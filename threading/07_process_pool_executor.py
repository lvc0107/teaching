"""Compare sequential CPU work with a process pool.

Each process has its own Python interpreter and GIL, which allows pure-Python
CPU tasks to run in parallel on separate cores when resources are available.
The benchmark includes starting and shutting down the pool, so small jobs
may not benefit. Process workers need picklable functions and arguments; the
module-level cpu_task function and integer arguments meet that requirement.
The assertion verifies that parallel execution preserves the expected values.

The process pool sends each independent task to a separate worker process:

    parent process: create pool -> submit tasks -> collect results -> shutdown
    worker process 0: [task 0: CPU] ------------------------------> result 0
    worker process 1: [task 1: CPU] ------------------------------> result 1
    worker process 2: [task 2: CPU] ------------------------------> result 2
    worker process 3: [task 3: CPU] ------------------------------> result 3
                        tasks can execute at the same time

Each process has its own interpreter and memory. Parallel speedup depends on
available cores and must outweigh process startup and data-transfer overhead.
"""
from concurrent.futures import ProcessPoolExecutor
from common import CPU_TASKS, CPU_ITERATIONS, cpu_task, runtime_info, timed


def main():
    runtime_info()
    with timed("Sequential CPU"):
        expected = [cpu_task() for _ in range(CPU_TASKS)]
    with timed("Process pool (including startup and shutdown)"):
        with ProcessPoolExecutor(max_workers=CPU_TASKS) as executor:
            actual = list(executor.map(cpu_task, [CPU_ITERATIONS] * CPU_TASKS))
    assert expected == actual


if __name__ == "__main__":
    main()
