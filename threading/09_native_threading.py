"""Show how a native BLAS library uses its own worker threads.

The matrix multiplication is performed by NumPy's native BLAS backend, which
may create threads independently of Python's threading module. threadpool_info
reports detected pools; threadpool_limits temporarily caps the BLAS pool
while the operation runs. Comparing limits demonstrates that more native
threads are not necessarily faster, especially when CPU resources are
limited. The fixed random seed makes the input reproducible.

Python makes one matrix-multiplication call; BLAS may fan that call out:

    Python thread:       a @ b
                            |
    NumPy/native BLAS:   split matrix work across native worker threads
                            +--> worker 0
                            +--> worker 1
                            +--> worker 2
                            +--> worker 3
                            |
                            +--> combine partial results

threadpool_limits(1) or (4) changes the maximum configured native pool size,
not the number of Python threads. A backend may choose to use fewer threads.
"""
import numpy as np
from threadpoolctl import threadpool_info, threadpool_limits
from common import timed

if __name__ == "__main__":
    rng = np.random.default_rng(42)
    a = rng.random((1000, 1000))
    b = rng.random((1000, 1000))
    print("Detected native libraries:", threadpool_info())
    for limit in (1, 4):
        with threadpool_limits(limits=limit, user_api="blas"):
            print("Configured pools:", threadpool_info())
            with timed(f"Matrix multiplication, BLAS limit={limit}"):
                result = a @ b
            print(f"Checksum: {result.sum():.3f}")
