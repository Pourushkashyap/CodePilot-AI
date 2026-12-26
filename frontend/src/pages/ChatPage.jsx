import React, { useState, useEffect, useCallback, useRef } from "react";
import { Compass, Sparkles, GitBranch, Menu } from "lucide-react";
import Sidebar from "../components/Sidebar.jsx";
import NewProjectModal from "../components/NewProjectModal.jsx";
import DependencyPanel from "../components/DependencyPanel.jsx";
import ChatMessage from "../components/ChatMessage.jsx";
import ChatInput from "../components/ChatInput.jsx";
import { projectApi, askApi } from "../api/client.js";

export default function ChatPage() {
  
  const [projects, setProjects] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [search, setSearch] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [showDependencyPanel, setShowDependencyPanel] = useState(false);
  const [asking, setAsking] = useState(false);
  const [loadingMessages, setLoadingMessages] = useState(false);
  const scrollRef = useRef(null);
  const streamIdRef = useRef(0);

  const loadProjects = useCallback(async () => {
    const data = await projectApi.list();
    setProjects(data);
    return data;
  }, []);

  useEffect(() => {
    loadProjects();
  }, [loadProjects]);

  useEffect(() => {
    if (!activeId) {
      setMessages([]);
      return;
    }
    setLoadingMessages(true);
    projectApi
      .messages(activeId)
      .then((data) => setMessages(data.messages))
      .finally(() => setLoadingMessages(false));
  }, [activeId]);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, asking]);

  async function handleNewProject(source) {
    const result = await projectApi.ingest(source);
    await loadProjects();
    setActiveId(result.project_id);
    setShowModal(false);
    setSidebarOpen(false);
  }

  async function handleSend(question) {
  if (!activeId) return;
  const streamId = ++streamIdRef.current;

  setMessages((prev) => [
    ...prev,
    {
      role: "user",
      content: question,
    },
    {
      role: "assistant",
      content: "",
      streaming: true,
      streamId,
    },
  ]);

  setAsking(true);

  try {
    await askApi.stream(
      activeId,
      question,
      (chunk) => {
        setMessages((prev) => {
          const updated = [...prev];
            const messageIndex = updated.findIndex((message) => message.streamId === streamId);
            if (messageIndex < 0) return prev;

            updated[messageIndex] = {
              ...updated[messageIndex],
            content:
                updated[messageIndex].content +
              chunk,
          };

          return updated;
        });
      },
      (sources) => {
        setMessages((prev) => {
          const updated = [...prev];
          const messageIndex = updated.findIndex((message) => message.streamId === streamId);
          if (messageIndex < 0) return prev;
          updated[messageIndex] = {
            ...updated[messageIndex],
            sources,
          };
          return updated;
        });
      }
    );

    setMessages((prev) => {
      const updated = [...prev];
      const messageIndex = updated.findIndex((message) => message.streamId === streamId);
      if (messageIndex < 0) return prev;
      updated[messageIndex] = {
        ...updated[messageIndex],
        streaming: false,
      };

      return updated;
    });
  } catch (err) {
    setMessages((prev) => {
      const updated = [...prev];
      const messageIndex = updated.findIndex((message) => message.streamId === streamId);
      if (messageIndex < 0) return prev;
      updated[messageIndex] = {
        role: "assistant",
        content:
          err.message ||
          "Streaming failed.",
      };

      return updated;
    });
  } finally {
    setAsking(false);
  }
}

  const filteredProjects = projects.filter((p) =>
    p.project_name.toLowerCase().includes(search.toLowerCase())
  );

  const activeProject = projects.find((p) => p.project_id === activeId);

  return (
    <div className="flex h-screen bg-base overflow-hidden">
      <Sidebar
        projects={filteredProjects}
        activeId={activeId}
        onSelect={(id) => {
          setActiveId(id);
          setSidebarOpen(false);
        }}
        onNew={() => {
          setSidebarOpen(false);
          setShowModal(true);
        }}
        search={search}
        onSearchChange={setSearch}
        mobileOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <main className="flex-1 flex flex-col min-w-0">
        <div className="md:hidden shrink-0 h-14 px-3 flex items-center gap-2 border-b border-hairline bg-base">
            <button
              onClick={() => setSidebarOpen(true)}
              aria-label="Open sidebar"
              className="w-9 h-9 flex items-center justify-center rounded-lg bg-panel border border-hairline text-muted hover:text-ink hover:bg-panelhover transition-colors"
            >
              <Menu size={18} />
            </button>

            <div className="w-7 h-7 rounded-md bg-amber flex items-center justify-center font-display font-bold text-base text-[13px]">
              C
            </div>

            <span className="font-display font-semibold text-[14px] tracking-tight">
              CodePilot AI
            </span>
          </div>
        {activeProject ? (
          <>
            <header className="shrink-0 border-b border-hairline px-6 py-3.5 flex items-center justify-between">
              <div className="min-w-0">
                <h1 className="font-display font-semibold text-[15px] text-ink truncate">
                  {activeProject.project_name}
                </h1>
                <p className="text-[11.5px] text-faint font-mono truncate">
                  {activeProject.project_type}
                </p>
              </div>
              <button
                onClick={() => setShowDependencyPanel(true)}
                className="flex items-center gap-1.5 shrink-0 bg-panel hover:bg-panelhover border border-hairline text-muted hover:text-ink text-[12.5px] font-medium rounded-lg px-3 py-1.5 transition-colors"
              >
                <GitBranch size={13} className="text-amber" />
                Dependencies
              </button>
            </header>

            <div ref={scrollRef} className="flex-1 overflow-y-auto">
              <div className="max-w-[720px] mx-auto px-6 py-6 space-y-5">
                {loadingMessages ? (
                  <div className="text-center text-[13px] text-faint py-10">Loading conversation…</div>
                ) : messages.length === 0 ? (
                  <div className="text-center py-16">
                    <div className="w-11 h-11 rounded-xl bg-panel border border-hairline flex items-center justify-center mx-auto mb-3">
                      <Sparkles size={18} className="text-amber" />
                    </div>
                    <p className="text-[14px] text-ink font-medium">Ask anything about this repo</p>
                    <p className="text-[12.5px] text-faint mt-1 max-w-xs mx-auto leading-relaxed">
                      Try "explain this whole project" for an overview, or ask about
                      a specific function or route.
                    </p>
                  </div>
                ) : (
                  messages.map((m, i) => (
    <ChatMessage
        key={i}
        role={m.role}
        content={m.content}
        intent={m.intent}
        sources={m.sources}
        streaming={m.streaming}
    />
))
                )}
                {asking && (
                  <div className="flex justify-start">
                    <div className="bg-panel border border-hairline rounded-2xl rounded-tl-md px-4 py-3 flex items-center gap-1.5">
                      <span className="w-1.5 h-1.5 rounded-full bg-teal animate-pulseNode" />
                      <span
                        className="w-1.5 h-1.5 rounded-full bg-teal animate-pulseNode"
                        style={{ animationDelay: "0.2s" }}
                      />
                      <span
                        className="w-1.5 h-1.5 rounded-full bg-teal animate-pulseNode"
                        style={{ animationDelay: "0.4s" }}
                      />
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="shrink-0 px-6 pb-5 pt-2">
              <div className="max-w-[720px] mx-auto">
                <ChatInput onSend={handleSend} disabled={asking} />
                <p className="text-[10.5px] text-faint text-center mt-2">
                  Answers are grounded in retrieved code — not the whole repository.
                </p>
              </div>
            </div>
          </>
        ) : (
          <div className="flex-1 flex items-center justify-center">
            <div className="text-center max-w-xs">
              <div className="w-12 h-12 rounded-xl bg-panel border border-hairline flex items-center justify-center mx-auto mb-4">
                <Compass size={20} className="text-amber" />
              </div>
              <p className="font-display font-semibold text-[16px] text-ink">
                Select or add a repository
              </p>
              <p className="text-[13px] text-faint mt-1.5 leading-relaxed">
                Choose a project from the sidebar, or ingest a new one to start
                asking questions about it.
              </p>
            </div>
          </div>
        )}
      </main>

      {showModal && (
        <NewProjectModal onClose={() => setShowModal(false)} onSubmit={handleNewProject} />
      )}

      {showDependencyPanel && activeId && (
        <DependencyPanel projectId={activeId} onClose={() => setShowDependencyPanel(false)} />
      )}
    </div>
  );
}
