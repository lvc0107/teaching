"""Run simulated blocking I/O concurrently using manually managed threads.

Each worker stores its result in a distinct list position, so workers do not
compete to update the same result. Starting all threads before joining them
lets their sleep-based I/O waits overlap.

Execution sketch (the OS schedules the worker threads while they wait):

    Main thread:  create workers -> start all -> join all -> print results
    worker-0:                        [I/O wait] -> store result[0]
    worker-1:                        [I/O wait] -> store result[1]
    worker-2:                        [I/O wait] -> store result[2]
                  <------ waits overlap; completion order can vary ------>

join() is necessary before printing results: without it, some entries may
still be None because their workers have not finished. It also keeps the
timed block from ending while work is still in progress. These are non-daemon
threads, so Python will normally wait for them during interpreter shutdown
even if this script omits join(); explicit joins still provide a clear
completion point and let the main thread safely consume results.

An exception in a worker is reported by that thread and does not automatically
propagate to the main thread or cancel other workers. Other threads continue.
A slow worker does not stop the others from running, but joining that worker
still makes the main thread wait for it before proceeding.

If a worker fails, its slot stays None; other workers still run:

    worker-0: [success] -> result[0] = 0
    worker-1: [exception] -> traceback in worker; result[1] remains None
    worker-2: [success] -> result[2] = 2
"""
from threading import Thread, current_thread
from common import TASKS, io_task, timed


def worker(task_id, results):
    result = io_task(task_id)
    print(f"{current_thread().name}: API {task_id}")
    results[task_id] = result


if __name__ == "__main__":
    results = [None] * TASKS
    threads = [
        Thread(target=worker, args=(i, results), name=f"worker-{i}")
        for i in range(TASKS)
    ]
    with timed("Concurrent I/O with threads"):
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    print(results)
