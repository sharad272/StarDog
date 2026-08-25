// Thin fetch wrappers around the FastAPI backend. In dev, Vite proxies
// /api/* to http://localhost:8000 (see vite.config.js); in production the
// built app is served by the same FastAPI process, so relative URLs work
// unchanged either way.

async function postJson(url, body) {
  const resp = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return resp.json();
}

export function getStatus() {
  return fetch("/api/status").then((r) => r.json());
}

export function getStats() {
  return fetch("/api/stats").then((r) => r.json());
}

export function runSparql(query) {
  return postJson("/api/sparql", { query });
}

export function askQuestion(question) {
  return postJson("/api/ask", { question });
}
