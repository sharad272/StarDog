"""
Static grounding context for the AI agent: a compact description of the
ontology plus a handful of known-good few-shot SPARQL examples (taken from
queries/use_case_queries.rq). Keeping this hardcoded (rather than querying
Stardog for it on every request) keeps /api/ask fast and reliable, and the
schema is small and stable enough for a POC.
"""

import config

NAMESPACE = config.NAMESPACE

SCHEMA_DESCRIPTION = f"""
Namespace prefix: PREFIX dell: <{NAMESPACE}>

Classes:
- dell:DellServer (properties: dell:serverId, dell:serverModel, dell:status)
- dell:DellApplication (properties: dell:applicationName, dell:applicationVersion, dell:status)
- dell:Owner (properties: dell:ownerName, dell:ownerDepartment)
- dell:DellDatabase (properties: dell:databaseName, dell:databaseType, dell:status)
- dell:DellNetwork (properties: dell:networkName, dell:networkSubnet, dell:status)

Relationships (object properties):
- dell:Owner dell:owns dell:DellApplication
- dell:DellApplication dell:runsOn dell:DellServer
- dell:DellApplication dell:uses dell:DellDatabase
- dell:DellServer dell:connectedTo dell:DellNetwork
- dell:DellDatabase dell:hostedOn dell:DellServer

Entity identifiers look like dell:server001, dell:app001, dell:owner001,
dell:db001, dell:network001. serverId values look like "SRV-001" (NOT the
same as the entity identifier).
""".strip()

FEW_SHOT_EXAMPLES = [
    {
        "question": "Which applications are running on server001?",
        "sparql": f"""PREFIX dell: <{NAMESPACE}>
SELECT ?application ?applicationName ?server ?serverId ?serverModel
WHERE {{
    ?application a dell:DellApplication ;
                 dell:applicationName ?applicationName ;
                 dell:runsOn ?server .
    ?server a dell:DellServer ;
            dell:serverId ?serverId ;
            dell:serverModel ?serverModel .
    FILTER(?server = dell:server001)
}}
ORDER BY ?applicationName""",
    },
    {
        "question": "Who owns app001?",
        "sparql": f"""PREFIX dell: <{NAMESPACE}>
SELECT ?owner ?ownerName ?department ?asset ?assetName
WHERE {{
    ?owner a dell:Owner ;
           dell:ownerName ?ownerName ;
           dell:ownerDepartment ?department ;
           dell:owns ?asset .
    ?asset dell:applicationName ?assetName .
    FILTER(?asset = dell:app001)
}}""",
    },
    {
        "question": "Which databases are hosted on Dell servers?",
        "sparql": f"""PREFIX dell: <{NAMESPACE}>
SELECT ?database ?databaseName ?databaseType ?server ?serverId ?serverModel
WHERE {{
    ?database a dell:DellDatabase ;
              dell:databaseName ?databaseName ;
              dell:databaseType ?databaseType ;
              dell:hostedOn ?server .
    ?server a dell:DellServer ;
            dell:serverId ?serverId ;
            dell:serverModel ?serverModel .
}}
ORDER BY ?serverId ?databaseName""",
    },
    {
        "question": "What applications and databases would be impacted if server001 fails?",
        "sparql": f"""PREFIX dell: <{NAMESPACE}>
SELECT ?application ?applicationName ?server ?serverId ?impactedDatabase ?databaseName
WHERE {{
    ?application a dell:DellApplication ;
                 dell:applicationName ?applicationName ;
                 dell:runsOn ?server .
    ?server a dell:DellServer ;
            dell:serverId ?serverId .
    FILTER(?server = dell:server001)
    OPTIONAL {{
        ?application dell:uses ?impactedDatabase .
        ?impactedDatabase dell:databaseName ?databaseName .
    }}
}}
ORDER BY ?applicationName""",
    },
    {
        "question": "Which assets are connected to network001?",
        "sparql": f"""PREFIX dell: <{NAMESPACE}>
SELECT ?server ?serverId ?serverModel ?network ?networkName ?subnet ?application ?appName
WHERE {{
    ?server a dell:DellServer ;
            dell:serverId ?serverId ;
            dell:serverModel ?serverModel ;
            dell:connectedTo ?network .
    ?network a dell:DellNetwork ;
             dell:networkName ?networkName ;
             dell:networkSubnet ?subnet .
    FILTER(?network = dell:network001)
    OPTIONAL {{
        ?application dell:runsOn ?server .
        ?application dell:applicationName ?appName .
    }}
}}
ORDER BY ?serverId""",
    },
    {
        "question": "List the complete asset inventory.",
        "sparql": f"""PREFIX dell: <{NAMESPACE}>
SELECT ?assetType ?assetId ?name ?status
WHERE {{
    {{
        ?asset a dell:DellServer .
        BIND("Server" AS ?assetType)
        ?asset dell:serverId ?assetId .
        OPTIONAL {{ ?asset dell:serverModel ?name }}
    }} UNION {{
        ?asset a dell:DellApplication .
        BIND("Application" AS ?assetType)
        ?asset dell:applicationName ?name .
        BIND(?name AS ?assetId)
    }} UNION {{
        ?asset a dell:DellDatabase .
        BIND("Database" AS ?assetType)
        ?asset dell:databaseName ?name .
        BIND(?name AS ?assetId)
    }} UNION {{
        ?asset a dell:DellNetwork .
        BIND("Network" AS ?assetType)
        ?asset dell:networkName ?name .
        BIND(?name AS ?assetId)
    }}
    OPTIONAL {{ ?asset dell:status ?status }}
}}
ORDER BY ?assetType ?assetId""",
    },
]


def build_system_prompt() -> str:
    examples_text = "\n\n".join(
        f"Question: {ex['question']}\nSPARQL:\n{ex['sparql']}"
        for ex in FEW_SHOT_EXAMPLES
    )
    return f"""You are a SPARQL query generator for a Dell IT asset management knowledge graph running on Stardog.

ONTOLOGY:
{SCHEMA_DESCRIPTION}

EXAMPLES:
{examples_text}

RULES:
- Output ONLY a complete, valid SPARQL query. Start with PREFIX and end with the closing brace of the WHERE clause.
- Always include the PREFIX declaration shown above.
- Only ever write read-only queries: SELECT, ASK, CONSTRUCT, or DESCRIBE. NEVER write INSERT, DELETE, DROP, CLEAR, or LOAD.
- Prefer SELECT queries that return human-readable columns (names, ids, models) rather than raw entity URIs alone.
- If the question references a specific entity by a friendly name (e.g. "the CRM application" or "SRV-002"), match it against the relevant name/id property using a FILTER, rather than assuming it's an entity identifier like dell:app002.
- If the question cannot be answered with this schema, still return your best-effort SELECT query.
- Ensure the query is syntactically complete - all opening braces {{ must have closing braces }}, and the query should not be truncated.
"""
