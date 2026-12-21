"""Submit independent tasks and observe their completion order and errors.

submit() returns a Future for each task. as_completed() yields futures as
they finish rather than in submission order, and result() either returns
the task's value or re-raises its exception in the collecting thread. The
simulated negative delay raises ValueError; handling it here lets the
remaining futures still be observed. Exiting the executor's with block waits
for its work to finish.

All three tasks are submitted, then observed in completion order:

    submit:  Future A (0.3s)   Future B (0.1s)   Future C (-0.2s)
    run:     [------ A ------] [-- B --]        [-- C -- raises ValueError]
    collect:                         B -> C (caught) -> A

Exact ordering can vary with scheduling. Calling result() is the point where
a worker's exception is re-raised in the main thread; a Future lets the
caller inspect success or failure after submission.
"""
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def task(delay):
    time.sleep(abs(delay))
    if delay < 0:
        raise ValueError("Simulated failure")
    return f"Finished after {delay} seconds"


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(task, d) for d in [0.3, 0.1, -0.2]]
        for future in as_completed(futures):
            try:
                print(future.result())
            except ValueError as exc:
                print(f"Handled error: {exc}")
