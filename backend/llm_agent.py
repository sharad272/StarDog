"""
NL -> SPARQL -> execute -> NL answer pipeline, powered by an open-source LLM
served through any OpenAI-compatible endpoint (Groq by default; xAI Grok,
Hugging Face Inference Providers, Ollama, etc. also work). Swap
config.LLM_BASE_URL / LLM_API_KEY / LLM_MODEL to use a different provider or
model with no code changes.
"""

import re
from typing import Dict, Optional

from openai import OpenAI

import config
from backend import stardog_client
from backend.ontology_context import build_system_prompt

_client: Optional[OpenAI] = None

# Never build a visualization subgraph from more entities than this, even if a
# query on a large production graph matches many results.
MAX_GRAPH_ENTITIES = 300


class LLMNotConfiguredError(RuntimeError):
    pass


def get_client() -> OpenAI:
    global _client
    config.reload_env()
    if not config.LLM_API_KEY:
        _client = None
        raise LLMNotConfiguredError(
            "No LLM API key is configured. Create a free key at "
            "https://console.groq.com/keys and add it to your .env file as "
            "GROQ_API_KEY=gsk_... (or set LLM_BASE_URL/LLM_API_KEY/LLM_MODEL "
            "to point at a different OpenAI-compatible provider)."
        )
    if _client is None:
        _client = OpenAI(base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY)
    return _client


SYSTEM_PROMPT = build_system_prompt()

CODE_FENCE_RE = re.compile(r"```(?:sparql|SPARQL)?\s*(.*?)```", re.DOTALL)


def _extract_sparql(raw_text: str) -> str:
    """Extract SPARQL from LLM response, handling markdown fences or raw queries."""
    match = CODE_FENCE_RE.search(raw_text)
    if match:
        return match.group(1).strip()
    
    # If no fence found, look for PREFIX line and extract from there
    lines = raw_text.strip().split("\n")
    prefix_idx = None
    for i, line in enumerate(lines):
        if line.strip().upper().startswith("PREFIX"):
            prefix_idx = i
            break
    
    if prefix_idx is not None:
        # Extract from PREFIX to end, removing any trailing explanation
        query_lines = lines[prefix_idx:]
        return "\n".join(query_lines).strip()
    
    return raw_text.strip()


def _chat(messages, temperature: float = 0.0, max_tokens: int = 600) -> str:
    response = get_client().chat.completions.create(
        model=config.LLM_MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content


def generate_sparql(question: str, previous_error: Optional[str] = None, previous_query: Optional[str] = None) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Question: {question}"},
    ]
    if previous_error and previous_query:
        messages.append(
            {
                "role": "user",
                "content": (
                    "That query failed to execute against Stardog.\n"
                    f"Query:\n{previous_query}\n\n"
                    f"Error:\n{previous_error}\n\n"
                    "Please fix the query and output only the corrected SPARQL."
                ),
            }
        )
    raw = _chat(messages, temperature=0.0, max_tokens=1000)
    return _extract_sparql(raw)


def summarize_answer(question: str, bindings: list) -> str:
    if not bindings:
        return "No matching data was found in the knowledge graph for that question."

    preview_rows = bindings[:15]
    columns = list(preview_rows[0].keys())
    lines = [" | ".join(columns)]
    for row in preview_rows:
        lines.append(" | ".join(str(row[c].get("value", "")) for c in columns))
    table_text = "\n".join(lines)

    messages = [
        {
            "role": "system",
            "content": (
                "You answer questions about a Dell IT asset knowledge graph using ONLY the "
                "provided query results table. Be concise (1-4 sentences), specific, and use "
                "the actual names/ids from the table. Do not mention SPARQL or the table itself."
            ),
        },
        {
            "role": "user",
            "content": f"Question: {question}\n\nQuery results:\n{table_text}\n\nAnswer the question.",
        },
    ]
    try:
        return _chat(messages, temperature=0.2, max_tokens=300).strip()
    except Exception:
        return _fallback_summary(bindings)


def _fallback_summary(bindings: list) -> str:
    count = len(bindings)
    return f"Found {count} matching result{'s' if count != 1 else ''} in the knowledge graph (see table below)."


def ask(question: str) -> Dict:
    result = {
        "question": question,
        "sparql": None,
        "answer": None,
        "columns": [],
        "rows": [],
        "graph": {"nodes": [], "edges": []},
        "graph_truncated": False,
        "error": None,
    }

    # 1. Generate SPARQL
    try:
        sparql_query = generate_sparql(question)
    except LLMNotConfiguredError as exc:
        result["error"] = str(exc)
        return result
    except Exception as exc:
        result["error"] = (
            f"Could not reach the LLM API ({config.LLM_BASE_URL}) for model "
            f"'{config.LLM_MODEL}'. Check your LLM_API_KEY/GROQ_API_KEY and internet "
            f"connection. Details: {exc}"
        )
        return result

    result["sparql"] = sparql_query

    # 2. Safety check
    if not stardog_client.is_read_only_query(sparql_query):
        result["error"] = "The generated query contained a write operation and was blocked for safety."
        return result

    # 3. Execute, with one self-correction retry on failure
    bindings = None
    last_error = None
    for attempt in range(2):
        try:
            query_form = stardog_client.detect_query_form(sparql_query)
            if query_form not in ("select", "ask"):
                # Coerce non-SELECT forms into something we can still show/execute safely.
                query_form = "select"
            raw_result = stardog_client.run_select(sparql_query)
            bindings = raw_result["results"]["bindings"]
            break
        except Exception as exc:
            last_error = str(exc)
            if attempt == 0:
                try:
                    sparql_query = generate_sparql(question, previous_error=last_error, previous_query=sparql_query)
                    result["sparql"] = sparql_query
                    if not stardog_client.is_read_only_query(sparql_query):
                        result["error"] = "The corrected query contained a write operation and was blocked for safety."
                        return result
                    continue
                except Exception as retry_exc:
                    last_error = str(retry_exc)
                    break

    if bindings is None:
        result["error"] = f"The generated SPARQL query failed to execute: {last_error}"
        return result

    # 4. Build table for the UI
    if bindings:
        result["columns"] = list(bindings[0].keys())
        result["rows"] = [
            {col: row.get(col, {}).get("value", "") for col in result["columns"]}
            for row in bindings
        ]

    # 5. Summarize in natural language
    try:
        result["answer"] = summarize_answer(question, bindings)
    except Exception:
        result["answer"] = _fallback_summary(bindings)

    # 6. Build a subgraph scoped to exactly the entities in this answer (never
    # the whole knowledge graph - important once the graph has thousands of
    # entities, e.g. a real 8k+ table production deployment).
    try:
        uris = stardog_client.extract_uris_from_bindings(bindings)
        if uris:
            if len(uris) > MAX_GRAPH_ENTITIES:
                uris = uris[:MAX_GRAPH_ENTITIES]
                result["graph_truncated"] = True
            result["graph"] = stardog_client.fetch_graph(uris)
    except Exception:
        pass  # graph view is a nice-to-have; never fail the whole request over it

    return result
