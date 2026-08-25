import time

from fastapi import APIRouter
from pydantic import BaseModel

from backend import stardog_client

router = APIRouter()

# Guard against a query on a large (e.g. 8k+ entity) production graph returning
# so many URIs that building a visualization subgraph becomes slow/unreadable.
MAX_GRAPH_ENTITIES = 300


class SparqlRequest(BaseModel):
    query: str


@router.post("/api/sparql")
def run_sparql(req: SparqlRequest):
    query = req.query.strip()
    if not query:
        return {"error": "Query is empty."}

    if not stardog_client.is_read_only_query(query):
        return {"error": "Only read-only queries (SELECT, ASK, CONSTRUCT, DESCRIBE) are allowed in this console."}

    form = stardog_client.detect_query_form(query)
    start = time.perf_counter()
    try:
        if form in ("construct", "describe"):
            turtle = stardog_client.run_construct_turtle(query)
            elapsed_ms = round((time.perf_counter() - start) * 1000)
            return {"form": form, "turtle": turtle, "elapsed_ms": elapsed_ms}
        else:
            raw_result = stardog_client.run_select(query)
            elapsed_ms = round((time.perf_counter() - start) * 1000)
            bindings = raw_result.get("results", {}).get("bindings", [])
            columns = raw_result.get("head", {}).get("vars", [])
            if not columns and bindings:
                columns = list(bindings[0].keys())
            rows = [
                {col: row.get(col, {}).get("value", "") for col in columns}
                for row in bindings
            ]

            # Build a visualization subgraph scoped to exactly what this query
            # returned - never the whole knowledge graph. This keeps the graph
            # view usable even on a production-sized graph with thousands of
            # entities: only the entities relevant to this query are fetched.
            graph = {"nodes": [], "edges": []}
            graph_truncated = False
            try:
                uris = stardog_client.extract_uris_from_bindings(bindings)
                if uris:
                    if len(uris) > MAX_GRAPH_ENTITIES:
                        uris = uris[:MAX_GRAPH_ENTITIES]
                        graph_truncated = True
                    graph = stardog_client.fetch_graph(uris)
            except Exception:
                pass  # graph view is a nice-to-have; never fail the query over it

            return {
                "form": form or "select",
                "columns": columns,
                "rows": rows,
                "elapsed_ms": elapsed_ms,
                "graph": graph,
                "graph_truncated": graph_truncated,
            }
    except Exception as exc:
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        return {"error": str(exc), "elapsed_ms": elapsed_ms}
