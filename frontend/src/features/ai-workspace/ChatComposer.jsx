import React, { useRef, useState } from "react";
import { ArrowUp, Square } from "lucide-react";
import { cn } from "../../lib/cn.js";

/**
 * Multiline composer. Enter sends, Shift+Enter inserts a newline, the
 * textarea auto-grows to 160px. The draft stays editable while a response
 * streams; Stop aborts client-side playback via AbortController.
 */
export default function ChatComposer({ onSend, onStop, asking, placeholder }) {
  const [value, setValue] = useState("");
  const ref = useRef(null);

  function resetHeight() {
    if (ref.current) ref.current.style.height = "auto";
  }

  function handleSubmit(e) {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed || asking) return;
    onSend(trimmed);
    setValue("");
    resetHeight();
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  }

  function handleInput(e) {
    setValue(e.target.value);
    e.target.style.height = "auto";
    e.target.style.height = `${Math.min(e.target.scrollHeight, 160)}px`;
  }

  return (
    <form
      onSubmit={handleSubmit}
      className={cn(
        "rounded-2xl border border-border-subtle bg-surface-1 transition-colors",
        "focus-within:border-accent focus-within:ring-1 focus-within:ring-accent/40"
      )}
    >
      <label htmlFor="chat-composer-input" className="sr-only">
        Ask about this codebase
      </label>
      <textarea
        id="chat-composer-input"
        ref={ref}
        value={value}
        onChange={handleInput}
        onKeyDown={handleKeyDown}
        rows={1}
        placeholder={placeholder || "Ask about this codebase…"}
        className="w-full resize-none bg-transparent px-4 pt-3.5 pb-1.5 text-[14px] text-primary placeholder:text-faint outline-none max-h-40"
      />
      <div className="flex items-center justify-between px-3 pb-2.5">
        <span className="text-[11px] text-faint hidden sm:block pl-1">
          Enter to send · Shift+Enter for a new line
        </span>
        <span className="sm:hidden" />
        <div className="flex items-center gap-2">
          {asking && (
            <button
              type="button"
              onClick={onStop}
              aria-label="Stop generating"
              className="inline-flex items-center gap-1.5 rounded-full border border-border-subtle bg-surface-2 px-3 h-8 text-[12px] font-medium text-secondary-text hover:text-primary transition-colors"
            >
              <Square size={12} /> Stop
            </button>
          )}
          <button
            type="submit"
            disabled={asking || !value.trim()}
            aria-label="Send message"
            className="w-8 h-8 flex items-center justify-center bg-accent hover:bg-accent-hover disabled:opacity-40 disabled:cursor-not-allowed text-on-accent rounded-full transition-colors"
          >
            <ArrowUp size={15} />
          </button>
        </div>
      </div>
    </form>
  );
}
