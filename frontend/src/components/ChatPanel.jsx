import { useRef, useState } from "react";
import { askQuestion } from "../api";
import { SUGGESTED_QUESTIONS } from "../sparqlExamples";

// AI Assistant chat panel - sends natural-language questions to /api/ask,
// renders the answer + generated SPARQL, and drives the graph panel to show
// the relevant subgraph.

const WELCOME = {
  role: "assistant",
  answer:
    "Hi! I'm your knowledge graph assistant. Ask me about servers, applications, databases, owners, or networks — try one of the suggestions above, or type your own question.",
};

export default function ChatPanel({ onGraphData, onShowGraphTab }) {
  const [messages, setMessages] = useState([WELCOME]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const messagesRef = useRef(null);

  function scrollToBottom() {
    requestAnimationFrame(() => {
      if (messagesRef.current) messagesRef.current.scrollTop = messagesRef.current.scrollHeight;
    });
  }

  async function sendMessage(question) {
    const text = (question ?? input).trim();
    if (!text || sending) return;

    setInput("");
    setSending(true);
    setMessages((prev) => [...prev, { role: "user", text }]);
    scrollToBottom();

    try {
      const data = await askQuestion(text);
      setMessages((prev) => [...prev, { role: "assistant", ...data }]);
      scrollToBottom();

      if (!data.error) {
        const hasNodes = data.graph && data.graph.nodes && data.graph.nodes.length > 0;
        onGraphData(data.graph || { nodes: [], edges: [] }, !!data.graph_truncated);
        if (hasNodes) onShowGraphTab();
      }
    } catch (err) {
      setMessages((prev) => [...prev, { role: "assistant", error: `Request failed: ${err}` }]);
      scrollToBottom();
    } finally {
      setSending(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    sendMessage();
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  }

  return (
    <>
      <div className="panel-toolbar chat-header">
        <div>
          <strong>AI Assistant</strong>
          <div className="chat-subtitle">Ask questions in plain English</div>
        </div>
      </div>

      <div id="suggested-questions">
        {SUGGESTED_QUESTIONS.map((q) => (
          <div className="chip" key={q} onClick={() => sendMessage(q)}>
            {q}
          </div>
        ))}
      </div>

      <div id="chat-messages" ref={messagesRef}>
        {messages.map((msg, i) => (
          <ChatMessage key={i} msg={msg} />
        ))}
        {sending && (
          <div className="msg msg-assistant">
            <div className="bubble typing-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        )}
      </div>

      <form id="chat-form" onSubmit={handleSubmit}>
        <textarea
          id="chat-input"
          placeholder="Ask about servers, apps, databases, owners, networks…"
          rows={2}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button type="submit" className="btn btn-primary" disabled={sending}>
          Send
        </button>
      </form>
    </>
  );
}

function ChatMessage({ msg }) {
  const [sparqlVisible, setSparqlVisible] = useState(false);

  if (msg.role === "user") {
    return (
      <div className="msg msg-user">
        <div className="bubble">{msg.text}</div>
      </div>
    );
  }

  const isError = !!msg.error;
  const text = isError ? msg.error : msg.answer;
  const rowCount = msg.rows ? msg.rows.length : 0;

  let metaText = msg.sparql ? `View generated SPARQL${rowCount ? ` · ${rowCount} result${rowCount === 1 ? "" : "s"}` : ""}` : null;
  if (metaText && msg.graph_truncated) metaText += " · graph truncated to 300 entities";

  return (
    <div className="msg msg-assistant">
      <div className={isError ? "bubble bubble-error" : "bubble"}>{text}</div>
      {msg.sparql && (
        <div className="msg-meta">
          <span className="sparql-toggle" onClick={() => setSparqlVisible((v) => !v)}>
            {sparqlVisible ? "▾" : "▸"} {metaText}
          </span>
        </div>
      )}
      {msg.sparql && sparqlVisible && <div className="sparql-block">{msg.sparql}</div>}
    </div>
  );
}
