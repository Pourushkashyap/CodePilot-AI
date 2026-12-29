import React from "react";
import { Moon, Sun } from "lucide-react";
import { useTheme } from "../../app/providers/useTheme.js";
import { cn } from "../../lib/cn.js";

const OPTIONS = [
  { mode: "dark", label: "Dark", Icon: Moon },
  { mode: "light", label: "Light", Icon: Sun },
];

/**
 * Segmented Dark / Light control used on auth pages, the app shell, and settings.
 * The container is capped at the parent width and each option keeps its icon
 * and label on one line (whitespace-nowrap) so nothing overflows or clips at
 * small viewport widths — buttons simply shrink their padding/gap below `sm`.
 */
export function ThemeToggle({ className }) {
  const { mode, setMode } = useTheme();
  return (
    <div
      role="group"
      aria-label="Appearance theme"
      className={cn(
        "flex max-w-full items-center rounded-lg border border-border-subtle bg-surface-1 p-0.5",
        className
      )}
    >
      {OPTIONS.map(({ mode: value, label, Icon }) => {
        const active = mode === value;
        return (
          <button
            key={value}
            type="button"
            aria-pressed={active}
            aria-label={`${label} theme`}
            title={label}
            onClick={() => setMode(value)}
            className={cn(
              "flex flex-1 min-w-0 items-center justify-center gap-1 whitespace-nowrap rounded-md px-2 py-1.5 text-[12px] font-medium transition-colors sm:gap-1.5 sm:px-3",
              active
                ? "bg-surface-hover text-primary shadow-pop"
                : "text-faint hover:text-secondary-text"
            )}
          >
            <Icon size={14} className="shrink-0" />
            <span>{label}</span>
          </button>
        );
      })}
    </div>
  );
}
