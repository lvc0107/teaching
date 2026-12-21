"""Force a check-then-act race while two threads buy the last item.

The barrier makes both threads read stock == 1 before either writes. Each
then independently decides the item is available, so both record a sale even
though they both write the remaining stock as zero. The GIL does not make a
multi-step business operation atomic; the barrier makes this interleaving
deterministic for demonstration.

The barrier forces this unsafe interleaving:

    buyer A: read stock=1 ---- wait at barrier ---- write stock=0; record sale
    buyer B: read stock=1 ---- wait at barrier ---- write stock=0; record sale
                                both proceed
    final:   2 sales recorded, but stock is 0

The stock value alone looks valid, but the invariant "sales <= starting
stock" has been broken. The barrier is only a teaching device to make the
race repeatable; real races depend on timing and workload.
"""
from threading import Barrier, Thread

stock = 1
sold = [False, False]
both_read = Barrier(2)


def buy(buyer):
    global stock
    available = stock
    both_read.wait()  # Both buyers have observed the original stock.
    if available > 0:
        stock = available - 1
        sold[buyer] = True


if __name__ == "__main__":
    threads = [Thread(target=buy, args=(i,)) for i in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"Sales: {sum(sold)} | stock: {stock}")
    assert sum(sold) == 2 and stock == 0  # Oversold, despite nonnegative stock.
