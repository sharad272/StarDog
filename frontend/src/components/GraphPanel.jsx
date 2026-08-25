import { useEffect, useRef } from "react";
import { DataSet } from "vis-data";
import { Network } from "vis-network";
import "vis-network/styles/vis-network.css";

// Graph visualization panel, built on vis-network.
//
// IMPORTANT: this panel never loads the whole knowledge graph. In a real
// deployment the graph can have thousands of entities (e.g. 8k+ tables), so
// rendering "everything" is neither useful nor performant. Instead, it only
// ever renders the scoped subgraph passed in via the `graph` prop - the
// result of a SPARQL query in the console, or a question answered by the AI
// Assistant.

const TYPE_COLORS = {
  DellServer: "#4FC3F7",
  DellApplication: "#81C784",
  DellDatabase: "#FFB74D",
  DellNetwork: "#BA68C8",
  Owner: "#F06292",
};
const TYPE_LABELS = {
  DellServer: "Server",
  DellApplication: "Application",
  DellDatabase: "Database",
  DellNetwork: "Network",
  Owner: "Owner",
};
const DEFAULT_COLOR = "#9aa4b2";

function colorFor(type) {
  return TYPE_COLORS[type] || DEFAULT_COLOR;
}

function toVisNode(n) {
  return {
    id: n.id,
    label: n.label,
    title: `${TYPE_LABELS[n.type] || n.type}: ${n.label}`,
    shape: "dot",
    size: n.type === "Owner" ? 16 : 20,
    color: {
      background: colorFor(n.type),
      border: colorFor(n.type),
      highlight: { background: colorFor(n.type), border: "#ffffff" },
    },
    font: { color: "#e6edf3", size: 13 },
  };
}

function toVisEdge(e, i) {
  return {
    id: `${e.source}-${e.relationship}-${e.target}-${i}`,
    from: e.source,
    to: e.target,
    label: e.relationship,
    arrows: "to",
    color: { color: "#48566b", highlight: "#0091EA" },
    font: { color: "#8b949e", size: 10, strokeWidth: 0, align: "middle" },
    smooth: { type: "dynamic" },
  };
}

export default function GraphPanel({ graph, truncated, totalEntities, onClear }) {
  const containerRef = useRef(null);
  const networkRef = useRef(null);
  const dataSetsRef = useRef(null);

  const nodes = (graph && graph.nodes) || [];
  const edges = (graph && graph.edges) || [];

  // Create the network once on mount.
  useEffect(() => {
    const nodesDS = new DataSet([]);
    const edgesDS = new DataSet([]);
    dataSetsRef.current = { nodesDS, edgesDS };

    const network = new Network(
      containerRef.current,
      { nodes: nodesDS, edges: edgesDS },
      {
        interaction: { hover: true, tooltipDelay: 100 },
        physics: {
          enabled: true,
          solver: "forceAtlas2Based",
          forceAtlas2Based: {
            gravitationalConstant: -70,
            springLength: 140,
            springConstant: 0.06,
            avoidOverlap: 0.6,
          },
          stabilization: { iterations: 150 },
        },
        edges: { smooth: { type: "dynamic" } },
      }
    );
    networkRef.current = network;

    return () => {
      network.destroy();
      networkRef.current = null;
      dataSetsRef.current = null;
    };
  }, []);

  // Replace the visible graph whenever the `graph` prop changes - always a
  // full replace, never a merge with previously shown data, so the view
  // always reflects "what was just asked" rather than accumulating forever.
  useEffect(() => {
    const ds = dataSetsRef.current;
    const network = networkRef.current;
    if (!ds || !network) return;

    ds.nodesDS.clear();
    ds.edgesDS.clear();
    if (nodes.length === 0) return;

    ds.nodesDS.add(nodes.map(toVisNode));
    ds.edgesDS.add(edges.map(toVisEdge));
    network.once("stabilizationIterationsDone", () => network.fit({ animation: { duration: 400 } }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [graph]);

  const statsText =
    nodes.length === 0
      ? totalEntities
        ? `0 shown · ${totalEntities.toLocaleString()} entities in graph`
        : ""
      : `${nodes.length} node${nodes.length === 1 ? "" : "s"} shown · ${edges.length} edge${
          edges.length === 1 ? "" : "s"
        }${truncated ? " (truncated)" : ""}`;

  return (
    <>
      <div className="panel-toolbar">
        <div className="legend" id="graph-legend">
          {Object.entries(TYPE_LABELS).map(([type, label]) => (
            <span className="legend-item" key={type}>
              <span className="legend-swatch" style={{ background: colorFor(type) }} />
              {label}
            </span>
          ))}
        </div>
        <div className="toolbar-spacer" />
        <span className="graph-stats">{statsText}</span>
        <button className="btn btn-ghost" onClick={onClear}>
          Clear
        </button>
      </div>
      <div className="graph-canvas-wrap">
        {/* vis-network takes full ownership of this div's DOM contents - it
            must never have React-rendered children, or React's reconciler
            and vis-network's direct DOM mutations will conflict (causing
            "Failed to execute 'removeChild'" crashes). */}
        <div id="graph-canvas" ref={containerRef} />
        {nodes.length === 0 && (
          <div className="graph-empty-state" id="graph-empty-state">
            <div className="empty-icon">🕸️</div>
            <div>Run a SPARQL query or ask the AI Assistant a question to visualize results here.</div>
            <div className="empty-hint">
              {"The graph is rendered on demand from query results only —\nnot the whole knowledge graph — so this stays fast even with thousands of entities."}
            </div>
          </div>
        )}
      </div>
    </>
  );
}
