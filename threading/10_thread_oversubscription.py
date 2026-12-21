"""Demonstrate oversubscription from nested Python and BLAS thread pools.

Four Python workers each perform a matrix multiplication. With a BLAS limit
of one, each worker uses at most one native BLAS thread; with a limit of four,
the native libraries may create more threads per worker. The latter can
produce far more runnable threads than available cores, increasing
scheduling, cache, and memory contention. Inputs are reused and the assertion
checks that changing pool sizes does not change results. Timings depend on
the installed BLAS backend and hardware; the larger limit is not always
slower or faster.

The nested pools can multiply the number of runnable threads:

    4 Python workers
       |       |       |       |
       v       v       v       v
    BLAS pool BLAS pool BLAS pool BLAS pool
    1 thread  1 thread  1 thread  1 thread   -> up to 4 native workers
    4 threads 4 threads 4 threads 4 threads  -> up to 16 native workers

The Python worker count stays at four; the BLAS limit applies to each
concurrent native operation. If that creates more runnable work than the
machine can execute at once, threads compete for cores and memory bandwidth.
"""
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from threadpoolctl import threadpool_info, threadpool_limits
from common import runtime_info, timed


def calculate(pair):
    a, b = pair
    return float((a @ b).sum())


if __name__ == "__main__":
    runtime_info()
    rng = np.random.default_rng(42)
    pairs = [(rng.random((900, 900)), rng.random((900, 900))) for _ in range(4)]
    results = []
    for limit in (1, 4):
        # Configure the process-wide BLAS pool outside worker threads.
        with threadpool_limits(limits=limit, user_api="blas"):
            print("Pools:", threadpool_info())
            with timed(f"4 Python workers, BLAS limit={limit}"):
                with ThreadPoolExecutor(max_workers=4) as executor:
                    results.append(list(executor.map(calculate, pairs)))
    assert np.allclose(*results)
    print("Compare timings; the exact native thread count depends on the backend.")
