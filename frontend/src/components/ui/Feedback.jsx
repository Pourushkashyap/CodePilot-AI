import React from "react";
import { AlertTriangle } from "lucide-react";
import { cn } from "../../lib/cn.js";

export function ErrorAlert({ message, className }) {
  if (!message) return null;
  return (
    <div
      role="alert"
      className={cn(
        "flex items-start gap-2 text-[13px] text-danger-text bg-danger-soft border border-danger/40 rounded-lg px-3 py-2",
        className
      )}
    >
      <AlertTriangle size={15} className="shrink-0 mt-px" />
      <span>{message}</span>
    </div>
  );
}

export function Skeleton({ className }) {
  return <div aria-hidden="true" className={cn("animate-pulse rounded-lg bg-surface-2", className)} />;
}

export function EmptyState({ icon: Icon, title, description, action, className }) {
  return (
    <div className={cn("text-center py-14 px-6", className)}>
      {Icon && (
        <div className="w-12 h-12 rounded-xl bg-surface-1 border border-border-subtle flex items-center justify-center mx-auto mb-4 text-accent-text">
          <Icon size={20} />
        </div>
      )}
      <p className="font-semibold text-[15px] text-primary">{title}</p>
      {description && (
        <p className="text-[13px] text-secondary-text mt-1.5 leading-relaxed max-w-sm mx-auto">
          {description}
        </p>
      )}
      {action && <div className="mt-5 flex justify-center">{action}</div>}
    </div>
  );
}
