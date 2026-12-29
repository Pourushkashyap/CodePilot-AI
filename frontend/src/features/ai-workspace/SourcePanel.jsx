import React, { useEffect, useState } from "react";
import { FileCode2, FileSearch, X } from "lucide-react";
import { Badge } from "../../components/ui/Badge.jsx";
import { cn } from "../../lib/cn.js";

function sourceKey(source, index) {
  return `${source.file || ""}|${source.name || ""}|${source.line_start ?? ""}|${index}`;
}

/**
 * Collapsible source-reference panel (third workspace region).
 * Data comes from the existing `sources` payload: file, name, type,
 * line_start/line_end. No snippet endpoint exists, so this panel shows the
 * full retrieval metadata rather than inventing code previews.
 */
export default function SourcePanel({ open, onClose, sources, focusIndex, focusNonce }) {
  const [selected, setSelected] = useState(0);

  useEffect(() => {
    setSelected(0);
  }, [sources]);

  useEffect(() => {
    if (focusNonce) setSelected(focusIndex || 0);
  }, [focusNonce, focusIndex]);

  useEffect(() => {
    if (!open) return undefined;
    const onKey = (e) => {
      if (e.key === "Escape") onClose?.();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  return (
    <>
      {open && (
        <button
          type="button"
          aria-label="Close sources panel"
          onClick={onClose}
          className="fixed inset-0 z-[70] bg-[var(--overlay)] lg:hidden cursor-default"
        />
      )}
      <aside
        aria-label="Retrieved sources"
        className={cn(
          "fixed inset-y-0 right-0 z-[80] w-[340px] max-w-[90vw] bg-surface-1 border-l border-border-subtle",
          "flex flex-col shadow-panel lg:shadow-none transition-transform duration-200",
          "lg:static lg:z-auto lg:h-auto lg:shrink-0",
          open ? "translate-x-0" : "translate-x-full lg:hidden"
        )}
      >
        <div className="flex items-center justify-between px-4 py-3.5 border-b border-border-subtle shrink-0">
          <div>
            <h2 className="font-semibold text-[14px] text-primary">Sources</h2>
            <p className="text-[11.5px] text-faint mt-0.5">Retrieved for the selected answer</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close sources"
            className="w-8 h-8 flex lg:hidden items-center justify-center rounded-lg text-faint hover:text-primary hover:bg-surface-hover transition-colors"
          >
            <X size={16} />
          </button>
          <span className="hidden lg:block text-[11px] font-mono text-faint">
            {sources?.length ? `${sources.length} ref${sources.length === 1 ? "" : "s"}` : ""}
          </span>
        </div>

        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {!sources || sources.length === 0 ? (
            <div className="px-3 py-10 text-center">
              <FileSearch size={22} className="mx-auto text-faint mb-3" aria-hidden="true" />
              <p className="text-[13px] text-secondary-text leading-relaxed">
                No sources for this answer yet. Ask a question about the code and the retrieved
                files will appear here.
              </p>
            </div>
          ) : (
            sources.map((source, i) => {
              const active = selected === i;
              const lines =
                source.line_start != null
                  ? `L${source.line_start}${source.line_end != null && source.line_end !== source.line_start ? `–${source.line_end}` : ""}`
                  : null;
              return (
                <button
                  key={sourceKey(source, i)}
                  type="button"
                  onClick={() => setSelected(i)}
                  aria-pressed={active}
                  className={cn(
                    "w-full text-left rounded-xl border px-3.5 py-3 transition-colors",
                    active
                      ? "border-accent/60 bg-accent-soft"
                      : "border-border-subtle bg-surface-1 hover:bg-surface-hover"
                  )}
                >
                  <div className="flex items-start gap-2.5">
                    <FileCode2 size={15} className={cn("mt-0.5 shrink-0", active ? "text-accent-text" : "text-faint")} />
                    <div className="min-w-0 flex-1">
                      <p className="font-mono text-[12px] text-primary break-all leading-snug">
                        {source.file || "Unknown file"}
                      </p>
                      <div className="flex flex-wrap items-center gap-1.5 mt-1.5">
                        {source.name && (
                          <span className="text-[12px] font-medium text-secondary-text truncate">
                            {source.name}
                          </span>
                        )}
                        {source.type && <Badge tone="secondary">{source.type}</Badge>}
                        {lines && <span className="font-mono text-[11px] text-faint">{lines}</span>}
                      </div>
                    </div>
                  </div>
                </button>
              );
            })
          )}
        </div>

        <p className="shrink-0 px-4 py-3 border-t border-border-subtle text-[11px] text-faint leading-relaxed">
          References are the chunks the retriever returned for this answer — the same set that
          grounded the response.
        </p>
      </aside>
    </>
  );
}
