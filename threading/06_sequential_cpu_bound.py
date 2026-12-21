"""Provide a sequential baseline for repeated CPU-bound Python work.

Each calculation runs to completion before the next starts. Unlike the I/O
example, the task spends its time executing Python instructions rather than
waiting, so the CPU is actively doing work during each call. The printed
results and runtime information make it possible to compare this baseline
with the threaded and process-pool examples.

The four tasks occupy the same calling thread one after another:

    Main thread: [task 0: CPU work][task 1: CPU work]
                 [task 2: CPU work][task 3: CPU work] -> print
    Core:        [  executing Python instructions continuously           ]

Unlike sequential I/O, there are no simulated waits for other tasks to
overlap. The timeline is a conceptual view; the OS can schedule other
processes or threads while this process runs.
"""
from common import CPU_ITERATIONS, CPU_TASKS, cpu_task, runtime_info, timed


def main():
    runtime_info()
    with timed("Sequential CPU-bound"):
        results = [cpu_task(CPU_ITERATIONS) for _ in range(CPU_TASKS)]
    print(f"Completed {len(results)} tasks sequentially: {results}")


if __name__ == "__main__":
    main()
