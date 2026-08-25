import { useEffect, useState } from "react";
import Header from "./components/Header.jsx";
import GraphPanel from "./components/GraphPanel.jsx";
import SparqlPanel from "./components/SparqlPanel.jsx";
import ChatPanel from "./components/ChatPanel.jsx";
import { getStatus, getStats } from "./api";

export default function App() {
  const [activeTab, setActiveTab] = useState("graph");
  const [graph, setGraph] = useState({ nodes: [], edges: [] });
  const [graphTruncated, setGraphTruncated] = useState(false);
  const [totalEntities, setTotalEntities] = useState(null);
  const [stardogStatus, setStardogStatus] = useState({ connected: "pending", database: "" });
  const [llmStatus, setLlmStatus] = useState({ configured: "pending", model: "" });

  useEffect(() => {
    getStatus()
      .then((data) => {
        setStardogStatus(data.stardog);
        setLlmStatus(data.llm);
      })
      .catch(() => {
        setStardogStatus({ connected: false });
        setLlmStatus({ configured: false });
      });

    // We deliberately never auto-fetch the whole graph - on a production-sized
    // knowledge graph (e.g. 8k+ entities) that would be slow and unreadable.
    // We only fetch the total count (for context in the empty state) and let
    // the user populate the view via a SPARQL query or an AI Assistant question.
    getStats()
      .then((data) => setTotalEntities(data.total))
      .catch(() => {});
  }, []);

  function handleGraphData(newGraph, truncated) {
    setGraph(newGraph);
    setGraphTruncated(!!truncated);
  }

  function handleClearGraph() {
    setGraph({ nodes: [], edges: [] });
    setGraphTruncated(false);
  }

  function showGraphTab() {
    setActiveTab("graph");
  }

  return (
    <div id="app">
      <Header stardogStatus={stardogStatus} llmStatus={llmStatus} />

      <main id="app-main">
        <section id="left-panel">
          <div className="tab-bar">
            <button
              className={`tab-btn ${activeTab === "graph" ? "active" : ""}`}
              onClick={() => setActiveTab("graph")}
            >
              🕸️ Graph Explorer
            </button>
            <button
              className={`tab-btn ${activeTab === "sparql" ? "active" : ""}`}
              onClick={() => setActiveTab("sparql")}
            >
              🔎 SPARQL Console
            </button>
          </div>

          <div className={`tab-pane ${activeTab === "graph" ? "active" : ""}`} id="tab-graph">
            <GraphPanel
              graph={graph}
              truncated={graphTruncated}
              totalEntities={totalEntities}
              onClear={handleClearGraph}
            />
          </div>

          <div className={`tab-pane ${activeTab === "sparql" ? "active" : ""}`} id="tab-sparql">
            <SparqlPanel onGraphData={handleGraphData} onShowGraphTab={showGraphTab} />
          </div>
        </section>

        <section id="right-panel">
          <ChatPanel onGraphData={handleGraphData} onShowGraphTab={showGraphTab} />
        </section>
      </main>
    </div>
  );
}
