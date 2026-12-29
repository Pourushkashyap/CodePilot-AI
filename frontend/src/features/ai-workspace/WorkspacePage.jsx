import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  ChevronDown,
  Compass,
  GitBranch,
  PanelRight,
  RefreshCw,
  Sparkles,
} from "lucide-react";
import Button from "../../components/ui/Button.jsx";
import { ErrorAlert, Skeleton } from "../../components/ui/Feedback.jsx";
import ChatMessage from "./ChatMessage.jsx";
import ChatComposer from "./ChatComposer.jsx";
import SourcePanel from "./SourcePanel.jsx";
import { useChatStream } from "./useChatStream.js";
import { useProjects } from "../repositories/useProjects.js";
import { projectApi } from "../../services/api/projects.api.js";
import { toUserMessage } from "../../services/api/errors.js";
import { lastProjectStorage } from "../../lib/tokenStorage.js";
import DependencyPanel from "../dependencies/DependencyPanel.jsx";
import { cn } from "../../lib/cn.js";

const SUGGESTIONS = [
  "Explain this whole project",
  "What are the main parts of this codebase?",
  "How is this project structured?",
];

function normalizeMessage(m) {
  return {
    id: m.message_id || `${m.role}-${m.created_at || Math.random()}`,
    role: m.role,
    content: m.content || "",
    intent: m.intent || null,
    sources: Array.isArray(m.sources) ? m.sources : null,
  };
}

export default function WorkspacePage() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const { projects } = useProjects();

  const [detail, setDetail] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loadingMessages, setLoadingMessages] = useState(true);
  const [error, setError] = useState("");

  const [selectedMessageId, setSelectedMessageId] = useState(null);
  const [sourcePanelOpen, setSourcePanelOpen] = useState(false);
  const [sourceFocus, setSourceFocus] = useState({ index: 0, nonce: 0 });
  const [depOpen, setDepOpen] = useState(false);

  const scrollRef = useRef(null);
  const stickToBottomRef = useRef(true);
  const messagesControllerRef = useRef(null);

  const handleSourcesReceived = useCallback((sources, messageId) => {
    setSelectedMessageId(messageId);
    setSourceFocus({ index: 0, nonce: Date.now() });
    if (window.matchMedia("(min-width: 1024px)").matches) setSourcePanelOpen(true);
  }, []);

  const { asking, send, stop } = useChatStream({
    projectId,
    setMessages,
    onSourcesReceived: handleSourcesReceived,
  });

  const loadMessages = useCallback(async () => {
    messagesControllerRef.current?.abort();
    const controller = new AbortController();
    messagesControllerRef.current = controller;
    setLoadingMessages(true);
    setError("");
    stickToBottomRef.current = true;
    try {
      const data = await projectApi.messages(projectId, controller.signal);
      const normalized = (Array.isArray(data.messages) ? data.messages : []).map(normalizeMessage);
      setDetail(data.project);
      setMessages(normalized);
      const lastWithSources = [...normalized]
        .reverse()
        .find((m) => m.role === "assistant" && m.sources?.length);
      setSelectedMessageId(lastWithSources?.id || null);
      lastProjectStorage.set(projectId);
    } catch (err) {
      if (err?.name === "AbortError" || err?.code === "ERR_CANCELED") return;
      setError(toUserMessage(err, "Couldn't load this conversation."));
      setDetail(null);
    } finally {
      if (!controller.signal.aborted) setLoadingMessages(false);
    }
  }, [projectId]);

  useEffect(() => {
    setSourcePanelOpen(false);
    setDepOpen(false);
    setSelectedMessageId(null);
    loadMessages();
    return () => messagesControllerRef.current?.abort();
  }, [loadMessages]);

  // Smart auto-scroll: only follow new content if the reader is near the bottom.
  useEffect(() => {
    const el = scrollRef.current;
    if (el && stickToBottomRef.current) {
      el.scrollTop = el.scrollHeight;
    }
  }, [messages, asking]);

  function handleScroll() {
    const el = scrollRef.current;
    if (!el) return;
    stickToBottomRef.current = el.scrollHeight - el.scrollTop - el.clientHeight < 140;
  }

  function handleSourceClick(message, _source, index) {
    setSelectedMessageId(message.id);
    setSourceFocus({ index, nonce: Date.now() });
    setSourcePanelOpen(true);
  }

  function handleProjectChange(nextId) {
    if (nextId === projectId) return;
    stop();
    navigate(`/workspace/${nextId}`);
  }

  const selectedMessage = useMemo(() => {
    const byId = messages.find((m) => m.id === selectedMessageId);
    if (byId) return byId;
    return [...messages].reverse().find((m) => m.role === "assistant" && m.sources?.length) || null;
  }, [messages, selectedMessageId]);

  const currentProject =
    detail || projects.find((p) => p.project_id === projectId) || null;
  const lastAssistant = [...messages].reverse().find((m) => m.role === "assistant");
  const showThinking = asking && lastAssistant?.streaming && !lastAssistant?.content;
  const showSuggestions = !loadingMessages && messages.length === 0;

  return (
    <div className="flex h-full min-h-0">
      <section className="flex-1 flex flex-col min-w-0 min-h-0">
        {/* Header: repository context + workspace actions */}
        <header className="shrink-0 border-b border-border-subtle px-4 sm:px-6 py-3 flex items-center gap-3">
          <div className="relative min-w-0 flex items-center">
            <label htmlFor="workspace-project-select" className="sr-only">
              Active repository
            </label>
            <select
              id="workspace-project-select"
              value={projectId}
              onChange={(e) => handleProjectChange(e.target.value)}
              className="max-w-[190px] sm:max-w-[240px] truncate appearance-none bg-transparent font-semibold text-[15px] text-primary pr-6 outline-none cursor-pointer"
            >
              {projects.map((p) => (
                <option key={p.project_id} value={p.project_id} className="bg-surface-1 text-primary">
                  {p.project_name}
                </option>
              ))}
              {projects.length === 0 && currentProject && (
                <option value={projectId} className="bg-surface-1 text-primary">
                  {currentProject.project_name}
                </option>
              )}
            </select>
            <ChevronDown size={14} className="absolute right-0 text-faint pointer-events-none" />
          </div>
          {currentProject?.project_type && (
            <span className="text-[11.5px] text-faint font-mono truncate hidden md:inline">
              {currentProject.project_type}
            </span>
          )}

          <div className="flex-1" />

          <Button
            variant="secondary"
            size="sm"
            onClick={() => setDepOpen(true)}
            className="shrink-0"
          >
            <GitBranch size={13} className="text-accent-text" />
            <span className="hidden sm:inline">Dependencies</span>
          </Button>
          <button
            type="button"
            onClick={() => setSourcePanelOpen((o) => !o)}
            aria-pressed={sourcePanelOpen}
            aria-label="Toggle sources panel"
            title="Toggle sources panel"
            className={cn(
              "shrink-0 w-8 h-8 flex items-center justify-center rounded-lg border transition-colors",
              sourcePanelOpen
                ? "bg-surface-hover border-border-strong text-accent-text"
                : "bg-surface-1 border-border-subtle text-secondary-text hover:text-primary hover:bg-surface-hover"
            )}
          >
            <PanelRight size={15} />
          </button>
        </header>

        {/* Message stream */}
        <div ref={scrollRef} onScroll={handleScroll} className="flex-1 overflow-y-auto min-h-0">
          <div className="max-w-[760px] mx-auto px-4 sm:px-6 py-6 space-y-5 w-full">
            <ErrorAlert message={error} />
            {error && (
              <Button variant="ghost" size="sm" onClick={loadMessages}>
                <RefreshCw size={13} /> Retry loading conversation
              </Button>
            )}

            {loadingMessages ? (
              <div className="space-y-4" aria-label="Loading conversation">
                <Skeleton className="h-16 w-2/3 ml-auto" />
                <Skeleton className="h-28 w-full" />
                <Skeleton className="h-16 w-1/2 ml-auto" />
              </div>
            ) : showSuggestions ? (
              <div className="text-center py-14">
                <div className="w-11 h-11 rounded-xl bg-surface-1 border border-border-subtle flex items-center justify-center mx-auto mb-3">
                  <Sparkles size={18} className="text-accent-text" />
                </div>
                <p className="text-[14px] text-primary font-medium">Ask anything about this repo</p>
                <p className="text-[12.5px] text-secondary-text mt-1 max-w-xs mx-auto leading-relaxed">
                  Try an overview first, or ask about a specific function or route.
                </p>
                <div className="flex flex-wrap justify-center gap-2 mt-5">
                  {SUGGESTIONS.map((suggestion) => (
                    <button
                      key={suggestion}
                      type="button"
                      disabled={asking}
                      onClick={() => send(suggestion)}
                      className="inline-flex items-center gap-1.5 rounded-full border border-border-subtle bg-surface-1 hover:border-accent/60 hover:text-accent-text px-3.5 py-1.5 text-[12.5px] text-secondary-text transition-colors disabled:opacity-50"
                    >
                      <Compass size={12} aria-hidden="true" />
                      {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((message) => (
                <ChatMessage
                  key={message.id}
                  message={message}
                  onSourceClick={handleSourceClick}
                />
              ))
            )}

            {showThinking && (
              <div className="flex justify-start" aria-label="Assistant is thinking">
                <div className="bg-surface-1 border border-border-subtle rounded-2xl rounded-tl-md px-4 py-3 flex items-center gap-1.5">
                  {[0, 1, 2].map((i) => (
                    <span
                      key={i}
                      className="w-1.5 h-1.5 rounded-full bg-secondary animate-bounce"
                      style={{ animationDelay: `${i * 0.15}s` }}
                    />
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Composer */}
        <div className="shrink-0 px-4 sm:px-6 pb-4 sm:pb-5 pt-2 border-t border-border-subtle bg-app">
          <div className="max-w-[760px] mx-auto">
            <ChatComposer
              onSend={send}
              onStop={stop}
              asking={asking}
              placeholder={
                currentProject
                  ? `Ask about ${currentProject.project_name}…`
                  : "Ask about this codebase…"
              }
            />
            <p className="text-[10.5px] text-faint text-center mt-2">
              Answers are grounded in retrieved code — not the whole repository.
            </p>
          </div>
        </div>
      </section>

      <SourcePanel
        open={sourcePanelOpen}
        onClose={() => setSourcePanelOpen(false)}
        sources={selectedMessage?.sources || []}
        focusIndex={sourceFocus.index}
        focusNonce={sourceFocus.nonce}
      />

      {depOpen && <DependencyPanel projectId={projectId} onClose={() => setDepOpen(false)} />}
    </div>
  );
}
