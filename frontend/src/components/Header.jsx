function StatusPill({ status, okText, errText }) {
  // status: "pending" | true | false
  const dotClass = status === "pending" ? "dot-pending" : status ? "dot-ok" : "dot-error";
  const text = status === "pending" ? okText : status ? okText : errText;
  return (
    <div className="status-pill">
      <span className={`dot ${dotClass}`}></span> {text}
    </div>
  );
}

export default function Header({ stardogStatus, llmStatus }) {
  return (
    <header id="app-header">
      <div className="header-left">
        <div className="logo-mark">KG</div>
        <div className="header-titles">
          <h1>Dell IT Asset Knowledge Graph</h1>
          <span className="subtitle">Stardog + Open-Source AI Explorer</span>
        </div>
      </div>
      <div className="header-right">
        <StatusPill
          status={stardogStatus.connected}
          okText={stardogStatus.connected === "pending" ? "Stardog: connecting…" : `Stardog: connected (${stardogStatus.database || ""})`}
          errText="Stardog: unreachable"
        />
        <StatusPill
          status={llmStatus.configured}
          okText={llmStatus.configured === "pending" ? "AI Model: loading…" : `AI Model: ${(llmStatus.model || "").split("/").pop()}`}
          errText="AI Model: not configured"
        />
      </div>
    </header>
  );
}
