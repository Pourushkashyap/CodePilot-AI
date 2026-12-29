import React from "react";
import { cn } from "../../lib/cn.js";

const VARIANTS = {
  primary:
    "bg-accent text-on-accent hover:bg-accent-hover font-semibold shadow-pop disabled:opacity-50",
  secondary:
    "bg-surface-1 text-primary border border-border-subtle hover:bg-surface-hover font-medium",
  ghost:
    "text-secondary-text hover:text-primary hover:bg-surface-hover font-medium",
  danger:
    "bg-danger-soft text-danger-text border border-danger/40 hover:opacity-90 font-medium",
};

const SIZES = {
  sm: "px-3 py-1.5 text-[12.5px] rounded-lg",
  md: "px-4 py-2.5 text-[13.5px] rounded-lg",
  icon: "w-9 h-9 rounded-lg p-0",
};

export default function Button({
  variant = "primary",
  size = "md",
  className,
  type = "button",
  ...props
}) {
  return (
    <button
      type={type}
      className={cn(
        "inline-flex items-center justify-center gap-2 transition-colors outline-none",
        "disabled:opacity-50 disabled:cursor-not-allowed",
        VARIANTS[variant],
        SIZES[size],
        className
      )}
      {...props}
    />
  );
}
