"""Compare sequential and threaded pure-Python CPU-bound calculations.

Both sections perform identical work and the assertion checks their results.
On a standard GIL-enabled CPython build, CPU-bound Python bytecode from these
threads cannot execute in parallel in one interpreter, so the thread pool
often adds overhead instead of speeding up the calculation. Runtime details
are printed because free-threaded builds and different machines can behave
differently.

On a GIL-enabled interpreter, the two threaded workers take turns running
Python bytecode rather than running it simultaneously:

    Sequential: task 0 [CPU] -> task 1 [CPU] -> task 2 [CPU] -> task 3 [CPU]
    Threads:    worker-0 [CPU] --wait-- [CPU] --wait-- [CPU] --->
                worker-1 --wait-- [CPU] --wait-- [CPU] --wait-- [CPU]
                            one thread holds the GIL at a time

The OS may schedule either thread on a core, but the GIL limits bytecode
execution to one thread at a time in this interpreter. Thread interleaving
is concurrency; it is not CPU parallelism for this workload.
"""
from concurrent.futures import ThreadPoolExecutor
from common import CPU_TASKS, CPU_ITERATIONS, cpu_task, runtime_info, timed


if __name__ == "__main__":
    runtime_info()
    with timed("Sequential CPU"):
        sequential = [cpu_task() for _ in range(CPU_TASKS)]
    with timed("Threaded CPU"):
        with ThreadPoolExecutor(max_workers=CPU_TASKS) as executor:
            threaded = list(executor.map(cpu_task, [CPU_ITERATIONS] * CPU_TASKS))
    assert sequential == threaded
