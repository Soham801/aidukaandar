"""Voice gateway entry point.

The gateway carries transcripts and entities. It never receives or emits a
price: the app prices every line on device (DECISION-23e362f7).
"""

from fastapi import FastAPI

app = FastAPI(title="AIDukaandar gateway")


@app.get("/v1/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
