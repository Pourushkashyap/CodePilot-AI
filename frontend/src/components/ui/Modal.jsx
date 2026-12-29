import React, { useEffect, useRef } from "react";
import { X } from "lucide-react";
import { cn } from "../../lib/cn.js";

/** Centered modal card with backdrop, Escape-to-close, and labelled dialog semantics. */
export function Modal({ open, onClose, title, description, children, labelledBy }) {
  const cardRef = useRef(null);

  useEffect(() => {
    if (!open) return undefined;
    const onKey = (e) => {
      if (e.key === "Escape") onClose?.();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center px-4 py-4">
      <button
        type="button"
        aria-label="Close dialog"
        onClick={onClose}
        className="absolute inset-0 bg-[var(--overlay)] backdrop-blur-[2px] cursor-default"
      />
      <div
        ref={cardRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby={labelledBy}
        className={cn(
          "relative flex max-h-full w-full max-w-md flex-col bg-surface-overlay border border-border-subtle rounded-2xl",
          "shadow-panel overflow-hidden animate-fade-up"
        )}
      >
        {(title || onClose) && (
          <div className="flex shrink-0 items-center justify-between px-5 py-4 border-b border-border-subtle">
            <div className="min-w-0">
              <h2 id={labelledBy} className="font-semibold text-[15px] text-primary truncate">
                {title}
              </h2>
              {description && (
                <p className="text-[12.5px] text-secondary-text mt-0.5 leading-relaxed">{description}</p>
              )}
            </div>
            {onClose && (
              <button
                type="button"
                onClick={onClose}
                aria-label="Close"
                className="text-faint hover:text-primary transition-colors p-1.5 rounded-md hover:bg-surface-hover shrink-0"
              >
                <X size={16} />
              </button>
            )}
          </div>
        )}
        <div className="min-h-0 min-w-0 flex-1 overflow-y-auto overflow-x-hidden">{children}</div>
      </div>
    </div>
  );
}
