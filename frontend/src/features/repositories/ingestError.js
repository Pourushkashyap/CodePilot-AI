import { toUserMessage } from "../../services/api/errors.js";

/**
 * Classifies a raw backend ingestion error into a clean, structured summary
 * for display, while keeping the complete original text for technical details.
 * Classification is driven by markers actually present in the error text —
 * fields are only shown when they could be extracted from the real error.
 */
export function parseIngestError(error, fallback = "Couldn't ingest this repository.") {
  const raw = toUserMessage(error, fallback);
  const fields = [];

  const pushField = (label, value) => {
    if (value) fields.push({ label, value });
  };

  const statusMatch = raw.match(/\b(\d{3})\s+([A-Z][A-Z_]{2,})\b/);
  const statusText = statusMatch ? `${statusMatch[1]} ${statusMatch[2]}` : null;

  // --- Gemini quota exhaustion (429 RESOURCE_EXHAUSTED) ---
  if (/RESOURCE_EXHAUSTED/i.test(raw) && /\b429\b/.test(raw)) {
    const modelMatch =
      raw.match(/'model'\s*:\s*'([^']+)'/) || raw.match(/\bmodel:\s*([a-z0-9.-]+)/i);
    const limitMatch = raw.match(/\blimit:\s*(\d+)/i);
    const retryMatch =
      raw.match(/'retryDelay'\s*:\s*'(\d+(?:\.\d+)?)s'/) ||
      raw.match(/\bretry in\s+(\d+(?:\.\d+)?)s\b/i);

    pushField("Error", "Gemini API quota exceeded");
    pushField("Status", statusText);
    pushField("Model", modelMatch?.[1]);
    if (limitMatch) {
      pushField(
        "Quota",
        /per minute/i.test(raw)
          ? `${limitMatch[1]} requests per minute`
          : `${limitMatch[1]} requests`
      );
    }
    if (retryMatch) {
      pushField("Retry information", `${Math.ceil(parseFloat(retryMatch[1]))} seconds`);
    }

    return {
      title: "Embedding Failed",
      summary:
        "Gemini's embedding request limit has been reached. Please wait before retrying or check your API quota.",
      fields,
      raw,
    };
  }

  // --- Invalid API key / authentication ---
  if (/API_KEY_INVALID/i.test(raw) || /invalid.*api key/i.test(raw)) {
    pushField("Error", "Invalid API key");
    pushField("Status", statusText);
    return {
      title: "Authentication Failed",
      summary:
        "The backend could not authenticate with the embedding provider. Check the server's API key configuration.",
      fields,
      raw,
    };
  }
  if (/\b401\b|\b403\b/.test(raw) && /api key|credential|permission|unauthor/i.test(raw)) {
    pushField("Error", "Authentication error");
    pushField("Status", statusText);
    return {
      title: "Authentication Failed",
      summary:
        "The backend could not authenticate with the embedding provider. Check the server's API key configuration.",
      fields,
      raw,
    };
  }

  // --- Other embedding failures ---
  if (/embedding/i.test(raw)) {
    pushField("Status", statusText);
    return {
      title: "Embedding Failed",
      summary: "The backend could not generate embeddings for this repository.",
      fields,
      raw,
    };
  }

  // --- Local path does not exist on the backend machine ---
  if (/path does not exist/i.test(raw)) {
    const pathMatch = raw.match(/Path does not exist:\s*(.+)/i);
    pushField("Path", pathMatch?.[1]?.trim());
    return {
      title: "Repository Path Not Found",
      summary:
        "This local path does not exist on the backend machine. Check the path and try again.",
      fields,
      raw,
    };
  }

  // --- Git clone / checkout failures ---
  if (/clone failed|checkout failed|git exit|fatal:/i.test(raw)) {
    const urlMatch = raw.match(/https?:\/\/[^\s'"]+/) || raw.match(/\bgit@[^\s'"]+/);
    const exitMatch = raw.match(/git exit\s+(\d+)/i);
    pushField("Repository", urlMatch?.[0]?.replace(/[:.,)]$/, ""));
    pushField("Git exit code", exitMatch?.[1]);
    return {
      title: "Repository Clone Failed",
      summary: "Git could not clone this repository. Check the URL or local path, then try again.",
      fields,
      raw,
    };
  }

  // --- Timeouts ---
  if (/timed?\s*out|timeout/i.test(raw)) {
    return {
      title: "Request Timed Out",
      summary:
        "The request took too long and was stopped. Large repositories can take a while — please try again.",
      fields,
      raw,
    };
  }

  // --- Generic: first line as the summary (full text stays in details) ---
  const firstLine = raw.split("\n").map((l) => l.trim()).find(Boolean) || fallback;
  return {
    title: "Ingestion Failed",
    summary: firstLine.length > 200 ? `${firstLine.slice(0, 200).trimEnd()}…` : firstLine,
    fields,
    raw,
  };
}
