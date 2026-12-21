"""Demonstrate race conditions and lock-protected alternatives.

The script compares concurrent counter increments, two withdrawals from one
balance, and two customers booking one seat. The safe versions protect each
check-and-update operation with a shared lock. The unsafe versions deliberately
leave those operations unprotected; barriers and short sleeps make competing
interleavings easier to observe. Results from the unsafe counter may vary,
while the withdrawal and seat-booking examples can violate their business
rules. The GIL does not make these multi-step operations atomic.

Overview of the three independent demonstrations:

    counter:  two threads increment shared state -> lock prevents lost updates
    balance:  two withdrawals check funds       -> unsafe check can overdraw
    seats:    two customers check one seat       -> unsafe check can oversell

Each safe operation holds the lock across both the check and its update.
"""
import random
import threading
import time

safe_counter = 0
race_counter = 0
lock = threading.Lock()
start_barrier = threading.Barrier(2)
safe_balance = 100
race_balance = 100
withdrawal_barrier = threading.Barrier(2)
safe_seat_available = True
race_seat_available = True
safe_bookings = []
race_bookings = []
seat_check_barrier = threading.Barrier(2)


def increment_safely():
    global safe_counter
    for _ in range(100_000):
        with lock:
            safe_counter += 1


def increment_with_race_condition():
    global race_counter
    start_barrier.wait()
    for _ in range(100):
        current_value = race_counter
        time.sleep(random.uniform(0.002, 0.01))
        race_counter = current_value + 1
        time.sleep(random.uniform(0, 0.005))


def withdraw_safely():
    global safe_balance
    with lock:
        if safe_balance >= 80:
            safe_balance -= 80


def withdraw_with_race_condition():
    global race_balance
    if race_balance >= 80:
        withdrawal_barrier.wait()
        race_balance -= 80


def book_seat_safely(customer):
    global safe_seat_available
    with lock:
        if safe_seat_available:
            safe_seat_available = False
            safe_bookings.append(customer)


def book_seat_with_race_condition(customer):
    global race_seat_available
    if race_seat_available:
        seat_check_barrier.wait()
        race_seat_available = False
        race_bookings.append(customer)


safe_thread_1 = threading.Thread(target=increment_safely)
safe_thread_2 = threading.Thread(target=increment_safely)
safe_thread_1.start()
safe_thread_2.start()
safe_thread_1.join()
safe_thread_2.join()

race_thread_1 = threading.Thread(target=increment_with_race_condition)
race_thread_2 = threading.Thread(target=increment_with_race_condition)
race_thread_1.start()
race_thread_2.start()
race_thread_1.join()
race_thread_2.join()

print(f"Thread-safe version with a lock: {safe_counter} (expected: 200000)")
print(f"Concurrent version with a race condition: {race_counter} (expected without a race: 200)")

safe_withdrawal_1 = threading.Thread(target=withdraw_safely)
safe_withdrawal_2 = threading.Thread(target=withdraw_safely)
safe_withdrawal_1.start()
safe_withdrawal_2.start()
safe_withdrawal_1.join()
safe_withdrawal_2.join()

race_withdrawal_1 = threading.Thread(target=withdraw_with_race_condition)
race_withdrawal_2 = threading.Thread(target=withdraw_with_race_condition)
race_withdrawal_1.start()
race_withdrawal_2.start()
race_withdrawal_1.join()
race_withdrawal_2.join()

print(f"Bank balance after safe withdrawals: {safe_balance} (cannot go below 0)")
print(f"Bank balance after racing withdrawals: {race_balance} (can go below 0)")

safe_booking_1 = threading.Thread(target=book_seat_safely, args=("Alice",))
safe_booking_2 = threading.Thread(target=book_seat_safely, args=("Bob",))
safe_booking_1.start()
safe_booking_2.start()
safe_booking_1.join()
safe_booking_2.join()

race_booking_1 = threading.Thread(target=book_seat_with_race_condition, args=("Alice",))
race_booking_2 = threading.Thread(target=book_seat_with_race_condition, args=("Bob",))
race_booking_1.start()
race_booking_2.start()
race_booking_1.join()
race_booking_2.join()

print(f"Bookings for one seat with a lock: {safe_bookings} (only one booking)")
print(f"Bookings for one seat with a race condition: {race_bookings} (overbooked)")
