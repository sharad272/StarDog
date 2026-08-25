"""
Stardog access layer for the Knowledge Graph Explorer web app.

Wraps pystardog with a few helpers that are reused by both the graph
visualization endpoint and the AI agent (for building the highlighted
subgraph that goes along with a natural-language answer).
"""

import re
from typing import Dict, List, Optional

import stardog

import config

NAMESPACE = config.NAMESPACE

# Object properties that represent edges in our graph model.
RELATIONSHIP_PREDICATES = ["owns", "runsOn", "uses", "connectedTo", "hostedOn"]

# Data properties that are good human-readable "name" candidates for a node,
# tried in this order.
LABEL_PROPERTIES = [
    "serverModel",
    "applicationName",
    "databaseName",
    "networkName",
    "ownerName",
]


def get_connection() -> stardog.Connection:
    return stardog.Connection(
        config.STARDOG_DB_NAME,
        endpoint=config.STARDOG_ENDPOINT,
        username=config.STARDOG_USERNAME,
        password=config.STARDOG_PASSWORD,
    )


def local_name(uri: str) -> str:
    """Extract the readable local part of a URI (after # or last /)."""
    if "#" in uri:
        return uri.rsplit("#", 1)[-1]
    return uri.rstrip("/").rsplit("/", 1)[-1]


def run_select(query: str) -> Dict:
    with get_connection() as conn:
        return conn.select(query)


def run_construct_turtle(query: str) -> str:
    with get_connection() as conn:
        result = conn.graph(query, content_type="text/turtle")
    if isinstance(result, bytes):
        return result.decode("utf-8", errors="replace")
    return str(result)


def _strip_line_comments(query: str) -> str:
    """Strip '# ...' comments without corrupting '#' fragment separators inside
    URIs like <http://example.org/dell-assets#>."""
    cleaned_lines = []
    for line in query.split("\n"):
        idx = line.find("#")
        while idx != -1:
            before = line[:idx]
            if before.count("<") <= before.count(">"):
                # '#' is not inside an unclosed <...> URI -> it's a real comment
                line = before
                break
            idx = line.find("#", idx + 1)
        cleaned_lines.append(line)
    return "\n".join(cleaned_lines)


def is_read_only_query(query: str) -> bool:
    """Best-effort guard so LLM-generated or user-submitted queries can't mutate data."""
    stripped = _strip_line_comments(query)
    forbidden = re.compile(
        r"\b(INSERT|DELETE|DROP|CLEAR|LOAD|CREATE|COPY|MOVE|ADD)\b", re.IGNORECASE
    )
    return not forbidden.search(stripped)


def detect_query_form(query: str) -> str:
    """Returns 'select', 'ask', 'construct', 'describe', or 'unknown'."""
    stripped = _strip_line_comments(query)
    stripped = re.sub(r"PREFIX\s+\S*\s*:\s*<[^>]*>", "", stripped, flags=re.IGNORECASE)
    stripped = re.sub(r"BASE\s*<[^>]*>", "", stripped, flags=re.IGNORECASE)
    match = re.search(r"\b(SELECT|ASK|CONSTRUCT|DESCRIBE)\b", stripped, re.IGNORECASE)
    return match.group(1).lower() if match else "unknown"


def _label_optional_clauses(entity_var: str = "entity") -> str:
    clauses = [f"OPTIONAL {{ ?{entity_var} rdfs:label ?l0 }}"]
    for i, prop in enumerate(LABEL_PROPERTIES, start=1):
        clauses.append(f"OPTIONAL {{ ?{entity_var} dell:{prop} ?l{i} }}")
    return "\n        ".join(clauses)


def _coalesce_vars() -> str:
    return ", ".join(["?l0"] + [f"?l{i}" for i in range(1, len(LABEL_PROPERTIES) + 1)])


def fetch_nodes(entity_uris: Optional[List[str]] = None, limit: Optional[int] = None) -> List[Dict]:
    """Fetch typed, labeled nodes.

    If entity_uris is given, fetch exactly those (scoped to a query/answer -
    the normal path). If entity_uris is None, fetch an arbitrary sample of up
    to `limit` entities - only used for explicit "browse a sample" actions,
    never automatically, since a production graph may have thousands of them.
    """
    values_clause = ""
    if entity_uris is not None:
        if not entity_uris:
            return []
        uri_list = " ".join(f"<{u}>" for u in entity_uris)
        values_clause = f"VALUES ?entity {{ {uri_list} }}"

    limit_clause = f"LIMIT {int(limit)}" if (entity_uris is None and limit) else ""

    query = f"""
    PREFIX dell: <{NAMESPACE}>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT ?entity ?type ?label
    WHERE {{
        {values_clause}
        ?entity a ?type .
        FILTER(STRSTARTS(STR(?type), "{NAMESPACE}"))
        {_label_optional_clauses()}
        BIND(COALESCE({_coalesce_vars()}) AS ?label)
    }}
    {limit_clause}
    """

    result = run_select(query)
    nodes = []
    seen = set()
    for binding in result["results"]["bindings"]:
        entity = binding["entity"]["value"]
        if entity in seen:
            continue
        seen.add(entity)
        entity_type = local_name(binding["type"]["value"])
        label = binding.get("label", {}).get("value") or local_name(entity)
        nodes.append(
            {
                "id": local_name(entity),
                "uri": entity,
                "type": entity_type,
                "label": label,
            }
        )
    return nodes


def fetch_edges(entity_uris: Optional[List[str]] = None) -> List[Dict]:
    """Fetch relationship edges. If entity_uris is given, restrict to edges within that set."""
    predicate_list = ", ".join(f"dell:{p}" for p in RELATIONSHIP_PREDICATES)
    restriction = ""
    if entity_uris is not None:
        if not entity_uris:
            return []
        uri_list = " ".join(f"<{u}>" for u in entity_uris)
        restriction = f"""
        VALUES ?source {{ {uri_list} }}
        VALUES ?target {{ {uri_list} }}
        """

    query = f"""
    PREFIX dell: <{NAMESPACE}>

    SELECT ?source ?predicate ?target
    WHERE {{
        {restriction}
        ?source ?predicate ?target .
        FILTER(?predicate IN ({predicate_list}))
    }}
    """

    result = run_select(query)
    edges = []
    for binding in result["results"]["bindings"]:
        edges.append(
            {
                "source": local_name(binding["source"]["value"]),
                "target": local_name(binding["target"]["value"]),
                "relationship": local_name(binding["predicate"]["value"]),
            }
        )
    return edges


def fetch_graph(entity_uris: Optional[List[str]] = None, limit: Optional[int] = None) -> Dict:
    nodes = fetch_nodes(entity_uris, limit=limit)
    # Scope edges to exactly the nodes we fetched (whether that's a specific
    # entity set from a query, or a bounded sample) so we never pull in edges
    # to entities outside what's actually being shown.
    node_uris = [n["uri"] for n in nodes]
    edges = fetch_edges(node_uris)
    known_ids = {n["id"] for n in nodes}
    edges = [e for e in edges if e["source"] in known_ids and e["target"] in known_ids]
    return {"nodes": nodes, "edges": edges}


def extract_uris_from_bindings(bindings: List[Dict]) -> List[str]:
    uris = []
    seen = set()
    for row in bindings:
        for value in row.values():
            if value.get("type") == "uri" and value["value"] not in seen:
                seen.add(value["value"])
                uris.append(value["value"])
    return uris
