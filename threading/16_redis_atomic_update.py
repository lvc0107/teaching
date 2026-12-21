"""Use a Redis Lua script to atomically sell the last item.

The script reads stock, checks it, and decrements it as one Redis operation;
separate GET and DECR calls from clients would allow a race between the check
and update. Two connections synchronize before invoking the script. The key
is unique per run and has a short expiry; the finally block deletes it and
closes the client. By default this targets local Redis, or REDIS_URL can point
to another disposable instance. This example requires a running Redis server.

Two clients invoke the script, but Redis executes each script atomically:

    client A ----\
                  +--> Redis: GET -> check > 0 -> DECR -> return 1
    client B ----/    Redis: GET -> check fails -> return 0
                      (the operations do not interleave)
    final key value: 0; exactly one client reports success

The unique key avoids colliding with other demo runs. The script combines
check and decrement server-side; separate client GET/DECR calls would race.
"""
import os
from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import redis

LUA = """
local stock = tonumber(redis.call('GET', KEYS[1]))
if stock and stock > 0 then
    redis.call('DECR', KEYS[1])
    return 1
end
return 0
"""


if __name__ == "__main__":
    url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    key = f"threading-demo:{uuid4()}:stock"
    client = redis.Redis.from_url(url, socket_timeout=5)
    client.set(key, 1, ex=120)
    start = Barrier(2)

    def buy():
        with redis.Redis.from_url(url, socket_timeout=5) as connection:
            start.wait(timeout=5)
            return connection.eval(LUA, 1, key) == 1

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(buy) for _ in range(2)]
            results = [f.result() for f in futures]
        stock = int(client.get(key))
        print(f"Results: {results} | stock: {stock}")
        assert sum(results) == 1 and stock == 0
    finally:
        client.delete(key)
        client.close()
