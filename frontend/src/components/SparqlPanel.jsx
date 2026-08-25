import { useState } from "react";
import { runSparql } from "../api";
import { SPARQL_EXAMPLES } from "../sparqlExamples";

// SPARQL Console panel - a lightweight, self-contained query editor + results
// viewer that talks to the /api/sparql proxy (keeps Stardog credentials
// server-side).

function escapeAttr(str) {
  return String(str ?? "");
}

export default function SparqlPanel({ onGraphData, onShowGraphTab }) {
  const [exampleIndex, setExampleIndex] = useState("");
  const [query, setQuery] = useState(SPARQL_EXAMPLES[0].query);
  const [running, setRunning] = useState(false);
  const [timingMs, setTimingMs] = useState(null);
  const [result, setResult] = useState({ empty: true });

  function handleExampleChange(e) {
    const value = e.target.value;
    setExampleIndex(value);
    if (value === "") return;
    setQuery(SPARQL_EXAMPLES[Number(value)].query);
  }

  async function runQuery() {
    const trimmed = query.trim();
    if (!trimmed || running) return;
    setRunning(true);
    setTimingMs(null);
    try {
      const data = await runSparql(trimmed);
      setResult(data);
      if (data.elapsed_ms !== undefined) setTimingMs(data.elapsed_ms);

      if (data.error) {
        // leave graph untouched on error
      } else if (data.rows && data.rows.length === 0) {
        onGraphData({ nodes: [], edges: [] }, false);
      } else if (data.graph) {
        onGraphData(data.graph, !!data.graph_truncated);
      }
    } catch (err) {
      setResult({ error: `Request failed: ${err}` });
    } finally {
      setRunning(false);
    }
  }

  function handleKeyDown(e) {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      runQuery();
    }
  }

  return (
    <>
      <div className="panel-toolbar">
        <select id="sparql-examples" value={exampleIndex} onChange={handleExampleChange}>
          <option value="">— Load example query —</option>
          {SPARQL_EXAMPLES.map((ex, i) => (
            <option value={i} key={i}>
              {ex.label}
            </option>
          ))}
        </select>
        <div className="toolbar-spacer" />
        <span className="query-timing">{timingMs !== null ? `${timingMs} ms` : ""}</span>
        <button className="btn btn-primary" disabled={running} onClick={runQuery}>
          {running ? "Running…" : "▶ Run Query"}
        </button>
      </div>
      <textarea
        id="sparql-editor"
        spellCheck={false}
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onKeyDown={handleKeyDown}
      />
      <div id="sparql-results">
        <ResultsView result={result} onShowGraphTab={onShowGraphTab} />
      </div>
    </>
  );
}

function ResultsView({ result, onShowGraphTab }) {
  if (result.empty) {
    return (
      <div className="results-empty">Choose an example query or write your own, then click "Run Query" (Ctrl+Enter).</div>
    );
  }

  if (result.error) {
    return <div className="results-error">{result.error}</div>;
  }

  if (result.turtle !== undefined) {
    return (
      <>
        <div className="results-meta">{(result.form || "").toUpperCase()} result (Turtle)</div>
        <div className="results-turtle">{result.turtle || "(empty graph)"}</div>
      </>
    );
  }

  const { columns, rows } = result;
  if (!rows || rows.length === 0) {
    return <div className="results-empty">No results found.</div>;
  }

  const graphNodeCount = result.graph && result.graph.nodes ? result.graph.nodes.length : 0;

  return (
    <>
      <div className="results-meta">
        {rows.length} result{rows.length === 1 ? "" : "s"}
        {graphNodeCount > 0 && (
          <>
            {" "}
            &nbsp;·&nbsp;{" "}
            <span className="view-graph-link" onClick={onShowGraphTab}>
              🕸️ View {graphNodeCount} entit{graphNodeCount === 1 ? "y" : "ies"} in Graph Explorer →
            </span>
          </>
        )}
        {result.graph_truncated && <span className="results-truncated-note"> (graph view truncated to first 300 entities)</span>}
      </div>
      <table className="results-table">
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c}>{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              {columns.map((c) => (
                <td key={c} title={escapeAttr(row[c])}>
                  {row[c]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
