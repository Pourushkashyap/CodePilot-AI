import React, { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Check,
  GitBranch,
  Loader2,
  MessagesSquare,
  RefreshCw,
} from "lucide-react";
import Button from "../../components/ui/Button.jsx";
import { Badge, TypeDot } from "../../components/ui/Badge.jsx";
import { ErrorAlert, Skeleton } from "../../components/ui/Feedback.jsx";
import { projectApi } from "../../services/api/projects.api.js";
import { toUserMessage } from "../../services/api/errors.js";
import { lastProjectStorage } from "../../lib/tokenStorage.js";
import { formatDate } from "./useProjects.js";
import DependencyPanel from "../dependencies/DependencyPanel.jsx";
import { cn } from "../../lib/cn.js";

function MetaCard({ label, children }) {
  return (
    <div className="rounded-xl border border-border-subtle bg-surface-1 px-4 py-3.5">
      <p className="text-[11px] font-semibold uppercase tracking-wide text-faint">{label}</p>
      <div className="mt-1.5 text-[13.5px] text-primary">{children}</div>
    </div>
  );
}

export default function RepositoryOverviewPage() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [detail, setDetail] = useState(null);
  const [listItem, setListItem] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [depOpen, setDepOpen] = useState(false);
  const [confirmingReindex, setConfirmingReindex] = useState(false);
  const [reindexing, setReindexing] = useState(false);
  const [notice, setNotice] = useState("");
  const controllerRef = useRef(null);

  const load = useCallback(async () => {
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    setLoading(true);
    setError("");
    try {
      // Detail fields (languages/frameworks/files/folders) are served by the
      // messages endpoint's `project` object; created_at comes from the list.
      const [detailRes, listRes] = await Promise.all([
        projectApi.messages(projectId, controller.signal),
        projectApi.list(controller.signal).catch(() => []),
      ]);
      setDetail(detailRes.project);
      setMessages(Array.isArray(detailRes.messages) ? detailRes.messages : []);
      setListItem((Array.isArray(listRes) ? listRes : []).find((p) => p.project_id === projectId) || null);
    } catch (err) {
      if (err?.name === "AbortError" || err?.code === "ERR_CANCELED") return;
      setError(toUserMessage(err, "Couldn't load this repository."));
    } finally {
      if (!controller.signal.aborted) setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    load();
    return () => controllerRef.current?.abort();
  }, [load]);

  useEffect(() => {
    if (detail) lastProjectStorage.set(projectId);
  }, [detail, projectId]);

  async function handleReindex() {
    const source = detail?.source || listItem?.source;
    if (!source || !confirmingReindex) {
      setConfirmingReindex(true);
      return;
    }
    setReindexing(true);
    setNotice("");
    try {
      await projectApi.ingest(source, true);
      setConfirmingReindex(false);
      setNotice("Repository re-indexed.");
      load();
    } catch (err) {
      setNotice("");
      setError(toUserMessage(err, "Re-indexing failed."));
      setConfirmingReindex(false);
    } finally {
      setReindexing(false);
    }
  }

  const recentMessages = messages.slice(-3);

  return (
    <div className="flex-1 overflow-y-auto min-h-0">
      <div className="max-w-5xl mx-auto px-5 sm:px-8 py-8 sm:py-10">
        <Link
          to="/repositories"
          className="inline-flex items-center gap-1.5 text-[12.5px] text-secondary-text hover:text-primary font-medium"
        >
          <ArrowLeft size={14} /> All repositories
        </Link>

        <ErrorAlert message={error} className="mt-5" />
        {notice && (
          <div className="mt-5 flex items-center gap-2 text-[13px] text-success-text bg-success-soft border border-success/30 rounded-lg px-3 py-2">
            <Check size={15} /> {notice}
          </div>
        )}

        {loading ? (
          <div className="mt-6 space-y-3" aria-label="Loading repository">
            <Skeleton className="h-9 w-64" />
            <Skeleton className="h-24 w-full" />
            <Skeleton className="h-24 w-full" />
          </div>
        ) : detail ? (
          <>
            <div className="flex flex-wrap items-start justify-between gap-4 mt-5">
              <div className="min-w-0">
                <h1 className="text-[26px] font-semibold text-primary tracking-tight truncate">
                  {detail.project_name}
                </h1>
                <div className="flex flex-wrap items-center gap-2 mt-2">
                  <Badge tone="success">Indexed</Badge>
                  <span className="inline-flex items-center gap-1.5 text-[12px] text-secondary-text">
                    <TypeDot projectType={detail.project_type} /> {detail.project_type}
                  </span>
                  {listItem?.created_at && (
                    <span className="text-[12px] text-faint">Added {formatDate(listItem.created_at)}</span>
                  )}
                </div>
                {detail.source && (
                  <p className="font-mono text-[12px] text-faint mt-2 break-all">{detail.source}</p>
                )}
              </div>
              <div className="flex items-center gap-2 shrink-0 flex-wrap">
                <Button variant="secondary" onClick={() => setDepOpen(true)}>
                  <GitBranch size={15} className="text-accent-text" /> Dependencies
                </Button>
                <Button onClick={() => navigate(`/workspace/${projectId}`)}>
                  <MessagesSquare size={15} /> Open workspace
                </Button>
              </div>
            </div>

            <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mt-8">
              <MetaCard label="Files">{detail.total_files ?? "—"}</MetaCard>
              <MetaCard label="Folders">{detail.total_folders ?? "—"}</MetaCard>
              <MetaCard label="Messages">{messages.length}</MetaCard>
              <MetaCard label="Type">{detail.project_type || "—"}</MetaCard>
            </div>

            <div className="grid md:grid-cols-2 gap-3 mt-3">
              <MetaCard label="Languages">
                {detail.languages?.length ? (
                  <div className="flex flex-wrap gap-1.5">
                    {detail.languages.map((lang) => (
                      <Badge key={lang} tone="accent">{lang}</Badge>
                    ))}
                  </div>
                ) : (
                  "—"
                )}
              </MetaCard>
              <MetaCard label="Frameworks">
                {detail.frameworks?.length ? (
                  <div className="flex flex-wrap gap-1.5">
                    {detail.frameworks.map((fw) => (
                      <Badge key={fw} tone="secondary">{fw}</Badge>
                    ))}
                  </div>
                ) : (
                  "—"
                )}
              </MetaCard>
            </div>

            <section className="mt-8">
              <div className="flex items-center justify-between mb-3">
                <h2 className="text-[13px] font-semibold uppercase tracking-wide text-secondary-text">
                  Conversation preview
                </h2>
                <button
                  type="button"
                  onClick={() => navigate(`/workspace/${projectId}`)}
                  className="text-[12.5px] text-accent-text hover:text-accent font-medium"
                >
                  Continue in workspace
                </button>
              </div>
              {recentMessages.length === 0 ? (
                <div className="rounded-xl border border-border-subtle bg-surface-1 px-5 py-8 text-center">
                  <p className="text-[13.5px] text-secondary-text">
                    No questions yet. Open the workspace and ask about this codebase.
                  </p>
                </div>
              ) : (
                <div className="space-y-2.5">
                  {recentMessages.map((m) => (
                    <div
                      key={m.message_id}
                      className={cn(
                        "rounded-xl border px-4 py-3 text-[13px] leading-relaxed",
                        m.role === "user"
                          ? "border-border-subtle bg-surface-1 text-primary ml-auto max-w-[85%]"
                          : "border-border-subtle bg-surface-2 text-secondary-text mr-auto max-w-[85%]"
                      )}
                    >
                      <p className="line-clamp-3">{m.content}</p>
                    </div>
                  ))}
                </div>
              )}
            </section>

            <section className="mt-8 rounded-xl border border-border-subtle bg-surface-1 px-5 py-4 flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-[13.5px] font-medium text-primary">Re-index this repository</p>
                <p className="text-[12.5px] text-faint mt-0.5">
                  Re-runs ingest with force, replacing stored chunks and dependency edges.
                </p>
              </div>
              <Button
                variant={confirmingReindex ? "danger" : "secondary"}
                onClick={handleReindex}
                disabled={reindexing || !detail.source}
              >
                {reindexing ? (
                  <Loader2 size={14} className="animate-spin" />
                ) : (
                  <RefreshCw size={14} />
                )}
                {reindexing ? "Re-indexing…" : confirmingReindex ? "Confirm re-index" : "Re-index"}
              </Button>
            </section>
          </>
        ) : (
          !error && (
            <p className="mt-6 text-[13.5px] text-secondary-text">Repository not found.</p>
          )
        )}
      </div>

      {depOpen && (
        <DependencyPanel projectId={projectId} onClose={() => setDepOpen(false)} />
      )}
    </div>
  );
}
