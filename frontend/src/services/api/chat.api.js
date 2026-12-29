import client, { API_URL } from "./client.js";
import { tokenStorage } from "../../lib/tokenStorage.js";

/**
 * Streaming protocol (backend/services/streaming.py) — preserved exactly:
 *   data: {chunk}\n\n                (12-char slices of the finished answer)
 *   event: sources\ndata: {json}\n\n
 *   event: done\ndata: END\n\n
 *
 * Note: plain-data chunks may contain raw newlines (the backend does not
 * escape them), so a data block's payload is everything after the first
 * "data: " prefix — matching the previous client's behavior.
 */
function parseEventBlock(block, onChunk, onSources) {
  if (!block) return;

  if (block.startsWith("event: sources")) {
    const data = block
      .split("\n")
      .filter((line) => line.startsWith("data: "))
      .map((line) => line.slice(6))
      .join("\n");
    if (onSources) {
      try {
        onSources(JSON.parse(data));
      } catch {
        onSources([]);
      }
    }
    return;
  }

  if (block.startsWith("event:")) return; // event: done

  if (block.startsWith("data: ")) {
    const chunk = block.slice(6);
    if (chunk !== "END" && onChunk) onChunk(chunk);
  }
}

export const chatApi = {
  ask: (projectId, question) =>
    client.post("/ask", { project_id: projectId, question }).then((r) => r.data),

  stream: async (projectId, question, { onChunk, onSources, signal } = {}) => {
    const token = tokenStorage.getToken();

    const response = await fetch(`${API_URL}/ask/stream`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: JSON.stringify({ project_id: projectId, question }),
      signal,
    });

    if (!response.ok) {
      let message = "Streaming request failed.";
      try {
        const body = await response.json();
        if (body?.detail) message = body.detail;
      } catch {
        /* non-JSON error body */
      }
      if (response.status === 401) {
        tokenStorage.clear();
        window.dispatchEvent(new CustomEvent("cp:unauthorized"));
      }
      throw new Error(message);
    }

    if (!response.body) throw new Error("Streaming is not supported in this browser.");

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, "\n");
      const events = buffer.split("\n\n");
      buffer = events.pop() || "";
      for (const event of events) parseEventBlock(event, onChunk, onSources);
    }

    // Flush any trailing block not terminated by a blank line.
    if (buffer) parseEventBlock(buffer, onChunk, onSources);
  },
};
