"""Run simulated non-blocking I/O as asyncio coroutines.

gather() schedules all coroutine calls and returns their results in input
order. Each coroutine yields at asyncio.sleep(), allowing the event loop to
run another task while this one waits. This overlaps the waits without
creating one OS thread per task; it is concurrency, not parallel execution
of Python code. asyncio.run() creates and closes the event loop.

The event loop switches tasks at each await; the waits overlap:

    Event loop: task 0 -> task 1 -> task 2 -> ... -> resume completed tasks
    task 0:     start -- await sleep -----------------> resume -> done
    task 1:            start -- await sleep ----------> resume -> done
    task 2:                   start -- await sleep ---> resume -> done
                       time spent waiting overlaps

Only one coroutine is actively running Python code on this event loop at a
time. While a coroutine is suspended at await, the loop can advance another.
"""
import asyncio
from common import TASKS, async_io_task, timed


async def main():
    with timed("Concurrent I/O with asyncio"):
        results = await asyncio.gather(
            *(async_io_task(i) for i in range(TASKS))
        )
    print(results)


if __name__ == "__main__":
    asyncio.run(main())
