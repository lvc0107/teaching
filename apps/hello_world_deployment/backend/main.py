from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, UTC

app = FastAPI(title="Hello Deploy", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (for development)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory counter (resets on restart — enough for this demo)
state = {"count": 0, "started_at": datetime.now(UTC).isoformat()}


@app.get("/")
def hello():
    return {
        "message": "Hello World 🚀",
        "env": "DEV",
        "started_at": state["started_at"],
    }


@app.get("/ping")
def ping():
    state["count"] += 1
    return {
        "invocations": state["count"],
        "message": f"This endpoint has been called {state['count']} time(s).",
    }


@app.get("/health")
def health():
    """Used by GitHub Actions and load balancers to verify the service is up."""
    return {"status": "ok!!!"}
