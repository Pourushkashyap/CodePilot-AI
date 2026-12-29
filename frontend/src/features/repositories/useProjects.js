import { useCallback, useEffect, useRef, useState } from "react";
import { projectApi } from "../../services/api/projects.api.js";
import { toUserMessage } from "../../services/api/errors.js";

/** Loads GET /projects with abort + stale-response protection. */
export function useProjects() {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const controllerRef = useRef(null);
  const sequenceRef = useRef(0);

  const reload = useCallback(async () => {
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    const sequence = ++sequenceRef.current;

    setLoading(true);
    setError("");
    try {
      const data = await projectApi.list(controller.signal);
      if (sequence !== sequenceRef.current) return;
      setProjects(Array.isArray(data) ? data : []);
    } catch (err) {
      if (sequence !== sequenceRef.current) return;
      if (err?.name === "AbortError" || err?.code === "ERR_CANCELED") return;
      setError(toUserMessage(err, "Couldn't load your repositories."));
    } finally {
      if (sequence === sequenceRef.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    reload();
    return () => controllerRef.current?.abort();
  }, [reload]);

  return { projects, loading, error, reload, setProjects };
}

export function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" });
}
