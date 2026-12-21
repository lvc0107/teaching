"""Call blocking functions from asyncio without blocking its event loop.

asyncio.to_thread() submits each synchronous io_task call to the loop's
thread pool and returns an awaitable. gather() waits for all these operations
and preserves input order in the results. This is useful for adapting
blocking I/O libraries; it does not make pure-Python CPU work parallel under
the usual CPython GIL.

The event loop remains responsive while worker threads perform blocking I/O:

    asyncio event loop: create awaits -> schedule other work -> collect results
          |                         ^
          v                         |
    thread pool: io_task(0) [wait] -+
                 io_task(1) [wait] ---> completed value
                 io_task(2) [wait] ---> completed value

to_thread() bridges sync code into an async program. It uses the event loop's
thread pool; the coroutine awaits completion but does not block the loop.
"""
import asyncio
from common import TASKS, io_task, timed


async def main():
    with timed("Blocking I/O offloaded to threads"):
        results = await asyncio.gather(
            *(asyncio.to_thread(io_task, i) for i in range(TASKS))
        )
    print(results)


if __name__ == "__main__":
    asyncio.run(main())
