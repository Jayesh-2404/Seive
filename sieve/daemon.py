"""Local compression daemon for the automatic adapter.

The agent plugin calls this process for every noisy tool result. A Python CLI
start costs about a second, so the plugin needs a warm daemon. This service
only exposes compression, stats and the original store. Repository retrieval
lives in http_server.py and is optional.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import __version__, tokenizer
from .compress import compress_text
from .store import STORE, event_stats, log_event

MAX_TEXT_BYTES = 5_000_000

app = FastAPI(title="Sieve daemon", version=__version__)


class CompressRequest(BaseModel):
    text: str
    kind: str = "auto"
    budget: int = 800


@app.get("/health")
def health() -> dict:
    return {"app": "sieve", "status": "ok", "version": __version__}


@app.post("/compress")
def compress(request: CompressRequest) -> dict:
    if len(request.text.encode("utf-8")) > MAX_TEXT_BYTES:
        raise HTTPException(status_code=413, detail="text is too large")
    result = compress_text(request.text, request.budget, request.kind)
    log_event("compress", result["tokens_before"], result["tokens_after"],
              kind=result["kind"], ref=result["ref"])
    return result


@app.get("/stats")
def stats() -> dict:
    return event_stats()


@app.get("/original/{ref}")
def original(ref: str, start: int | None = None, end: int | None = None) -> dict:
    try:
        text = STORE.get(ref, start, end)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"ref": ref, "text": text, "tokens": tokenizer.count(text)}


def run(host: str = "127.0.0.1", port: int = 43117) -> None:
    import uvicorn
    uvicorn.run(app, host=host, port=port, log_level="warning")


if __name__ == "__main__":
    run()
