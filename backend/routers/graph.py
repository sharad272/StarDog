from fastapi import APIRouter, HTTPException, Query

import config
from backend import stardog_client

router = APIRouter()

# This endpoint is NOT called automatically by the UI - the Graph Explorer only
# ever renders the subgraph scoped to a SPARQL query or an AI Assistant answer.
# On a production-sized graph (e.g. 8k+ tables/entities) rendering "everything"
# is neither useful nor performant, so this is capped and only used for
# on-demand, explicit "browse a sample" actions.
MAX_FULL_GRAPH_ENTITIES = 500


@router.get("/api/graph")
def get_graph(limit: int = Query(default=150, le=MAX_FULL_GRAPH_ENTITIES, ge=1)):
    try:
        return stardog_client.fetch_graph(entity_uris=None, limit=limit)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to load graph from Stardog: {exc}")


@router.get("/api/stats")
def get_stats():
    """Counts of actual data entities (servers, apps, databases, ...), not
    ontology/schema triples like owl:Class or sh:NodeShape declarations."""
    try:
        query = f"""
        PREFIX dell: <{config.NAMESPACE}>
        SELECT ?type (COUNT(?s) AS ?count)
        WHERE {{
            ?s a ?type .
            FILTER(STRSTARTS(STR(?type), "{config.NAMESPACE}"))
        }}
        GROUP BY ?type
        ORDER BY DESC(?count)
        """
        result = stardog_client.run_select(query)
        breakdown = []
        total = 0
        for binding in result["results"]["bindings"]:
            type_name = stardog_client.local_name(binding["type"]["value"])
            count = int(binding["count"]["value"])
            breakdown.append({"type": type_name, "count": count})
            total += count
        return {"total": total, "breakdown": breakdown}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to load stats from Stardog: {exc}")
