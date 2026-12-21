"""Run blocking I/O tasks with a bounded reusable thread pool.

The executor manages worker-thread creation and reuse. With four workers and
ten tasks, at most four simulated waits happen at once, so work completes in
roughly three batches rather than ten sequential waits. map() returns results
in input order, even if workers finish in another order. Leaving the with
block waits for submitted tasks to finish before the results are printed.

With ten tasks and four workers, the queue drains in batches:

    worker-0: [task 0] [task 4] [task 8]
    worker-1: [task 1] [task 5] [task 9]
    worker-2: [task 2] [task 6]
    worker-3: [task 3] [task 7]
               batch 1   batch 2   batch 3
    results:   [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]  (input order)

The worker assignment and finish order are not guaranteed; the diagram
illustrates the maximum concurrency and approximate three-wait duration.
"""
from concurrent.futures import ThreadPoolExecutor
from common import TASKS, io_task, timed


if __name__ == "__main__":
    with timed("Pool with 4 workers"):
        with ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(io_task, range(TASKS)))
    print(results)
