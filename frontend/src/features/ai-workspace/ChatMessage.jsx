import React, { lazy, memo, Suspense, useState } from "react";
import { Check, Compass, Copy, Crosshair, FileCode2 } from "lucide-react";

// Markdown + syntax highlighting is the heaviest part of the bundle;
// load it only when an assistant message actually renders.
const MarkdownContent = lazy(() => import("./MarkdownContent.jsx"));

function sourceLabel(source) {
  const name = source.name || (source.file ? source.file.split(/[\\/]/).pop() : "source");
  const start = source.line_start;
  const end = source.line_end;
  let lines = "";
  if (start != null && end != null && end !== start) lines = ` · L${start}–${end}`;
  else if (start != null) lines = ` · L${start}`;
  else if (end != null) lines = ` · L${end}`;
  return { name, lines };
}

function CopyMessageButton({ content }) {
  const [copied, setCopied] = useState(false);
  async function copy() {
    try {
      await navigator.clipboard.writeText(content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    } catch {
      /* clipboard unavailable */
    }
  }
  return (
    <button
      type="button"
      onClick={copy}
      aria-label="Copy response"
      className="inline-flex items-center gap-1.5 text-[11.5px] font-medium text-faint hover:text-primary transition-colors"
    >
      {copied ? <Check size={13} className="text-success-text" /> : <Copy size={13} />}
      {copied ? "Copied" : "Copy"}
    </button>
  );
}

function ChatMessage({ message, onSourceClick }) {
  const { role, content, intent, sources, streaming, stopped } = message;
  const isUser = role === "user";

  if (isUser) {
    return (
      <div className="flex justify-end animate-fade-up">
        <div className="max-w-[85%] sm:max-w-[75%] bg-accent-soft border border-accent/25 rounded-2xl rounded-tr-md px-4 py-2.5">
          <p className="text-[14px] text-primary leading-relaxed whitespace-pre-wrap">{content}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex justify-start animate-fade-up group">
      <div className="max-w-full w-full min-w-0">
        {intent && intent !== "casual" && (
          <div className="flex items-center gap-1.5 mb-2 ml-1">
            {intent === "broad" ? (
              <Compass size={12} className="text-secondary" aria-hidden="true" />
            ) : (
              <Crosshair size={12} className="text-secondary" aria-hidden="true" />
            )}
            <span className="text-[10.5px] uppercase tracking-wide text-secondary font-mono font-medium">
              {intent === "broad" ? "Project overview" : "Targeted answer"}
            </span>
          </div>
        )}

        <div className="bg-surface-1 border border-border-subtle rounded-2xl rounded-tl-md px-4 py-3">
          {content ? (
            <>
              <Suspense
                fallback={
                  <p className="text-[14px] leading-relaxed whitespace-pre-wrap">{content}</p>
                }
              >
                <MarkdownContent content={content} />
              </Suspense>
              {streaming && (
                <span aria-hidden="true" className="inline-block ml-1 animate-pulse text-accent-text">
                  ▌
                </span>
              )}
            </>
          ) : streaming ? (
            <span className="text-[13px] text-faint italic">Thinking…</span>
          ) : null}
          {stopped && (
            <p className="mt-2 text-[11.5px] text-warm">Generation stopped — showing the streamed portion.</p>
          )}
        </div>

        {sources && sources.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-2 ml-1" aria-label="Sources">
            {sources.map((source, i) => {
              const { name, lines } = sourceLabel(source);
              return (
                <button
                  key={`${source.file || ""}-${source.name || ""}-${i}`}
                  type="button"
                  onClick={() => onSourceClick?.(message, source, i)}
                  title={source.file || name}
                  className="flex items-center gap-1.5 bg-surface-1 border border-border-subtle hover:border-accent/50 rounded-md px-2 py-1 text-[11px] transition-colors"
                >
                  <FileCode2 size={11} className="text-faint shrink-0" aria-hidden="true" />
                  <span className="font-mono text-secondary-text truncate max-w-[200px]">
                    {name}
                    {lines}
                  </span>
                </button>
              );
            })}
          </div>
        )}

        {content && !streaming && (
          <div className="mt-1.5 ml-1 opacity-100 lg:opacity-0 lg:group-hover:opacity-100 lg:focus-within:opacity-100 transition-opacity">
            <CopyMessageButton content={content} />
          </div>
        )}
      </div>
    </div>
  );
}

export default memo(ChatMessage, (prev, next) => prev.message === next.message);
