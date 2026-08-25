"""
Dell Assets Knowledge Graph Explorer - FastAPI application.

Serves the built React frontend (graph visualization + SPARQL console + AI
agent chat) and exposes the API endpoints it calls.

Run with:
    uvicorn backend.main:app --reload --port 8000

The frontend is a Vite + React app in frontend/. It's built ahead of time into
frontend/dist/ (see frontend/README or the project README), so this server
has no Node.js dependency at runtime - only the pre-built static files.
"""

import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import config
from backend import stardog_client
from backend.routers import ask, graph, sparql

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIST_DIR = os.path.join(BASE_DIR, "frontend", "dist")

app = FastAPI(title="Dell Assets Knowledge Graph Explorer")

app.include_router(graph.router)
app.include_router(sparql.router)
app.include_router(ask.router)

_assets_dir = os.path.join(FRONTEND_DIST_DIR, "assets")
if os.path.isdir(_assets_dir):
    app.mount("/assets", StaticFiles(directory=_assets_dir), name="assets")


@app.get("/")
def index():
    index_path = os.path.join(FRONTEND_DIST_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(
            status_code=500,
            detail=(
                "Frontend build not found. Run 'npm install && npm run build' "
                "inside the frontend/ directory first."
            ),
        )
    return FileResponse(index_path)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/status")
def status():
    config.reload_env()
    stardog_connected = True
    stardog_error = None
    try:
        stardog_client.run_select("SELECT ?s WHERE { ?s a ?type } LIMIT 1")
    except Exception as exc:
        stardog_connected = False
        stardog_error = str(exc)

    return {
        "stardog": {"connected": stardog_connected, "error": stardog_error, "database": config.STARDOG_DB_NAME},
        "llm": {"configured": bool(config.LLM_API_KEY), "model": config.LLM_MODEL, "base_url": config.LLM_BASE_URL},
    }
