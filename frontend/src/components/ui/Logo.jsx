import React from "react";
import { cn } from "../../lib/cn.js";

export function LogoMark({ className }) {
  return (
    <div
      aria-hidden="true"
      className={cn(
        "w-8 h-8 rounded-lg bg-accent text-on-accent flex items-center justify-center font-bold text-[15px] shrink-0",
        className
      )}
    >
      C
    </div>
  );
}

export function Logo({ compact = false, className }) {
  return (
    <span className={cn("flex items-center gap-2.5 min-w-0", className)}>
      <LogoMark />
      {!compact && (
        <span className="font-semibold text-[15px] tracking-tight text-primary truncate">
          CodePilot AI
        </span>
      )}
    </span>
  );
}
