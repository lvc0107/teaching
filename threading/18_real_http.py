"""Compare real HTTP clients against a temporary local mock API.

The local server handles requests on separate server threads and delays each
response, simulating network latency without external internet access. The
client performs the same requests sequentially, with a thread pool, and with
an asyncio client; each response is checked and the result sets are compared.
The async client reuses one AsyncClient connection pool. Finally, the server
is shut down and its serving thread is joined so the script exits cleanly.

All client modes request the same local endpoints, each delayed by the mock:

    clients:   sequential  -> one request at a time -> about TASKS * DELAY
               threads     -> several requests in flight together
               asyncio     -> several requests awaited together
                             |
                             v
    local server: accept request -> handler sleeps DELAY -> return JSON
    cleanup:      shutdown server -> join serving thread -> close socket

The server itself uses request threads, so the concurrent client modes can
receive overlapping responses. This isolates client-side coordination while
keeping the demo independent of real APIs and network connectivity.
"""
import asyncio
import json
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import httpx
from common import TASKS, DELAY, timed


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(DELAY)
        body = json.dumps({"api": self.path}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


async def async_fetch(urls):
    async with httpx.AsyncClient(timeout=15, trust_env=False) as client:
        async def fetch(url):
            response = await client.get(url)
            response.raise_for_status()
            return response.json()
        return await asyncio.gather(*(fetch(url) for url in urls))


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    urls = [f"http://127.0.0.1:{server.server_port}/api/{i}" for i in range(TASKS)]
    try:
        with httpx.Client(timeout=15, trust_env=False) as client:
            def fetch(url):
                response = client.get(url)
                response.raise_for_status()
                return response.json()

            with timed("HTTP sequential"):
                sequential = [fetch(url) for url in urls]
            with timed("HTTP threaded"):
                with ThreadPoolExecutor(max_workers=TASKS) as pool:
                    threaded = list(pool.map(fetch, urls))
        with timed("HTTP async"):
            asynchronous = asyncio.run(async_fetch(urls))
        assert sequential == threaded == asynchronous
        print(asynchronous)
    finally:
        server.shutdown()
        worker.join()
        server.server_close()
