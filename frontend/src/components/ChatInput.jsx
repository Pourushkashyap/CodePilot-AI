import React, { useState, useRef } from "react";
import { ArrowUp, Loader2 } from "lucide-react";

export default function ChatInput({ onSend, disabled, placeholder }) {
  const [value, setValue] = useState("");
  const ref = useRef(null);

  function handleSubmit(e) {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
    if (ref.current) ref.current.style.height = "auto";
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
    e.target.style.height = Math.min(e.target.scrollHeight, 160) + "px";
  }

  return (
    <form onSubmit={handleSubmit} className="relative">
      <textarea
        ref={ref}
        value={value}
        onChange={handleInput}
        onKeyDown={handleKeyDown}
        rows={1}
        disabled={disabled}
        placeholder={placeholder || "Ask about this codebase…"}
        className="w-full resize-none bg-panel border border-hairline rounded-2xl pl-4 pr-12 py-3.5 text-[14px] text-ink placeholder:text-faint focus:border-amber focus:ring-1 focus:ring-amber/40 transition-colors outline-none max-h-40"
      />
      <button
        type="submit"
        disabled={disabled || !value.trim()}
        className="absolute right-2.5 bottom-2.5 w-8 h-8 flex items-center justify-center bg-amber hover:bg-amber-dim disabled:opacity-40 disabled:cursor-not-allowed text-base rounded-full transition-colors"
      >
        {disabled ? <Loader2 size={15} className="animate-spin" /> : <ArrowUp size={15} />}
      </button>
    </form>
  );
}
