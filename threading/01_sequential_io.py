"""Demonstrate blocking I/O performed one task at a time.

Each call to io_task sleeps for DELAY to simulate waiting for a network
response. The list comprehension does not start the next call until the
current one returns, so ten tasks take about 10 * DELAY seconds.

Timeline (each bracket is one simulated I/O wait):

    time  --->  0      .25     .50     .75    ...
    task 0       [wait]
    task 1               [wait]
    task 2                       [wait]
    ...

There is just the main OS thread making these calls; this example does not
create one thread per task. While time.sleep is waiting, that thread is
blocked and the OS can schedule other runnable threads or processes. The CPU
core is therefore not busy doing this task's work during the wait. Cores are
hardware execution resources; OS threads are schedulable execution contexts,
and the OS may move them between cores. This differs from CPU-bound work,
where a runnable thread spends time executing instructions on a core.
"""

from common import TASKS, io_task, timed


if __name__ == "__main__":
    with timed("Sequential I/O"):
        results = [io_task(i) for i in range(TASKS)]
    print(results)