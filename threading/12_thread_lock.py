"""Protect the stock check and update as one critical section.

The start barrier lets both buyer threads reach the competition together.
The lock then serializes the availability check, decrement, and sale record:
the first buyer consumes the only item and the second sees no stock. Keeping
all related state changes under the same lock prevents the check-then-act
race shown in 11_race_condition.py.

The lock makes the check-and-decrement indivisible relative to the buyers:

    buyer A: wait at start -> acquire lock -> see 1 -> decrement to 0 -> unlock
    buyer B: wait at start -> wait for lock ---------------------> see 0 -> unlock
    result:  one successful sale; stock remains 0

Which buyer wins is nondeterministic, but no buyer can pass the stock check
at the same time as another buyer.
"""
from threading import Barrier, Lock, Thread

stock = 1
sold = [False, False]
lock = Lock()
start = Barrier(2)


def buy(buyer):
    global stock
    start.wait()
    with lock:
        if stock > 0:
            stock -= 1
            sold[buyer] = True


if __name__ == "__main__":
    threads = [Thread(target=buy, args=(i,)) for i in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"Sales: {sum(sold)} | stock: {stock}")
    assert sum(sold) == 1 and stock == 0
