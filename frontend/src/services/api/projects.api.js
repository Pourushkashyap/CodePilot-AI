import client from "./client.js";

export const projectApi = {
  list: (signal) =>
    client.get("/projects", { signal }).then((r) => r.data),

  // `force` mirrors the backend IngestRequest field (re-index when true);
  // the resumed-fast-path response is returned when false.
  ingest: (source, force = false) =>
    client.post("/ingest", { source, force }).then((r) => r.data),

  messages: (projectId, signal) =>
    client.get(`/projects/${projectId}/messages`, { signal }).then((r) => r.data),
};
