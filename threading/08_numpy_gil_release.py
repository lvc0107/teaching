"""Compare a NumPy workload sequentially and across Python threads.

Each thread receives a separate array, avoiding shared writes. NumPy's
sin/sum operations run mainly in compiled native code and may release the
GIL, allowing threads to execute in parallel. The equality check confirms
the work matches; speedup is not guaranteed because CPU count, memory
bandwidth, NumPy build, and scheduling overhead affect performance.

The same four independent arrays are processed in each run:

    sequential: calculate(A0) -> calculate(A1) -> calculate(A2) -> calculate(A3)
    threads:    worker-0: calculate(A0) [native NumPy]
                worker-1: calculate(A1) [native NumPy]
                worker-2: calculate(A2) [native NumPy]
                worker-3: calculate(A3) [native NumPy]
                              native work may overlap

The Python threads coordinate the calls, while NumPy's compiled operations
do the numerical work and may release the GIL. This differs from a pure
Python CPU loop; actual parallelism depends on the NumPy operation and build.
"""
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from common import runtime_info, timed


def calculate(array):
    # Independent float arrays; ufunc runs in compiled native code.
    return float(np.sin(array).sum())


if __name__ == "__main__":
    runtime_info()
    arrays = [np.linspace(0, 100, 2_000_000) for _ in range(4)]
    with timed("Sequential NumPy"):
        expected = [calculate(a) for a in arrays]
    with timed("NumPy with Python threads"):
        with ThreadPoolExecutor(max_workers=4) as executor:
            actual = list(executor.map(calculate, arrays))
    assert np.allclose(expected, actual)
    print("Same results. Speedup depends on CPU and memory bandwidth.")
