import React, { useEffect } from "react";
import { X } from "lucide-react";
import { cn } from "../../lib/cn.js";

/** Right-side drawer (dependencies, source panel on small screens). */
export function Drawer({ open, onClose, title, subtitle, icon: Icon, children, wide }) {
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
    <div className="fixed inset-0 z-[90] flex justify-end" role="dialog" aria-modal="true" aria-label={title}>
      <button
        type="button"
        aria-label="Close panel"
        onClick={onClose}
        className="absolute inset-0 bg-[var(--overlay)] backdrop-blur-[2px] cursor-default"
      />
      <div
        className={cn(
          "relative w-full bg-surface-1 border-l border-border-subtle h-full flex flex-col shadow-panel animate-fade-up",
          wide ? "max-w-lg" : "max-w-md"
        )}
      >
        <div className="flex items-center justify-between px-5 py-4 border-b border-border-subtle shrink-0">
          <div className="flex items-center gap-2 min-w-0">
            {Icon && (<Icon size={16} className="text-accent-text shrink-0" />)}
            <div className="min-w-0">
              <h2 className="font-semibold text-[15px] text-primary truncate">{title}</h2>
              {subtitle && <p className="text-[11.5px] text-faint truncate mt-0.5">{subtitle}</p>}
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="text-faint hover:text-primary transition-colors p-1.5 rounded-md hover:bg-surface-hover shrink-0"
          >
            <X size={16} />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto px-5 py-4">{children}</div>
      </div>
    </div>
  );
}
