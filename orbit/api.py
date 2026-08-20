"""FastAPI + Control Center."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from orbit.brain import Orbit

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"

app = FastAPI(title="ORBIT", version="1.0.0", description="AI-native payment operations workspace.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
if WEB.exists():
    app.mount("/static", StaticFiles(directory=str(WEB)), name="static")

_ORBIT = Orbit()


class Query(BaseModel):
    q: str


@app.get("/")
def home():
    return FileResponse(WEB / "index.html")


@app.get("/styles.css")
def css():
    return FileResponse(WEB / "styles.css")


@app.get("/app.js")
def js():
    return FileResponse(WEB / "app.js")


@app.get("/health")
def health() -> dict[str, str]:
    return {"ok": "true", "product": "orbit"}


@app.get("/v1/snapshot")
def snapshot() -> dict[str, Any]:
    return _ORBIT.snapshot()


@app.get("/v1/graph/{node_id}")
def graph(node_id: str) -> dict[str, Any]:
    return _ORBIT.graph.neighbors(node_id)


@app.post("/v1/search")
def search(body: Query) -> dict[str, Any]:
    return {"hits": _ORBIT.search(body.q)}


@app.post("/v1/ingest/{signal_id}")
def ingest(signal_id: str) -> dict[str, Any]:
    try:
        return _ORBIT.ingest(signal_id)
    except KeyError as exc:
        raise HTTPException(404, f"unknown signal {exc}") from exc
