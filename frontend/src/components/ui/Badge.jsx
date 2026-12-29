import React from "react";
import { cn } from "../../lib/cn.js";

const TONES = {
  neutral: "bg-surface-2 text-secondary-text border-border-subtle",
  accent: "bg-accent-soft text-accent-text border-accent/30",
  secondary: "bg-secondary-soft text-secondary border-secondary/30",
  warm: "bg-warm-soft text-warm border-warm/30",
  success: "bg-success-soft text-success-text border-success/30",
  danger: "bg-danger-soft text-danger-text border-danger/30",
};

export function Badge({ tone = "neutral", className, children }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 text-[11px] font-medium",
        TONES[tone],
        className
      )}
    >
      {children}
    </span>
  );
}

export function TypeDot({ projectType }) {
  const type = projectType || "";
  const color =
    type.includes("Python") && type.includes("Node")
      ? "bg-warm"
      : type.includes("Python")
        ? "bg-accent"
        : type.includes("Node")
          ? "bg-secondary"
          : "bg-faint";
  return <span aria-hidden="true" className={cn("w-1.5 h-1.5 rounded-full shrink-0", color)} />;
}
