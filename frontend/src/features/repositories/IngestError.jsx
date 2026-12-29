import React, { useState } from "react";
import { AlertTriangle, Check, ChevronDown, Copy } from "lucide-react";
import { cn } from "../../lib/cn.js";

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    try {
      const area = document.createElement("textarea");
      area.value = text;
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      document.execCommand("copy");
      document.body.removeChild(area);
      return true;
    } catch {
      return false;
    }
  }
}

/**
 * Structured ingestion error: short human summary + extracted fields up front,
 * complete original backend error preserved in collapsible Technical Details.
 */
export default function IngestError({ error }) {
  const [copied, setCopied] = useState(false);
  if (!error) return null;

  const { title, summary, fields, raw } = error;

  async function handleCopy() {
    if (await copyText(raw)) {
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    }
  }

  return (
    <div
      role="alert"
      className="min-w-0 rounded-lg border border-danger/40 bg-danger-soft px-3.5 py-3"
    >
      <div className="flex items-start gap-2 min-w-0">
        <AlertTriangle size={15} className="shrink-0 mt-px text-danger-text" aria-hidden="true" />
        <div className="min-w-0 flex-1">
          <p className="text-[13.5px] font-semibold text-danger-text">{title}</p>
          <p className="mt-1 text-[12.5px] leading-relaxed text-secondary-text [overflow-wrap:anywhere]">
            {summary}
          </p>

          {fields.length > 0 && (
            <dl className="mt-3 space-y-2">
              {fields.map(({ label, value }) => (
                <div key={label} className="flex items-baseline gap-2 min-w-0">
                  <dt className="shrink-0 text-[10.5px] font-semibold uppercase tracking-wide text-faint">
                    {label}
                  </dt>
                  <dd className="min-w-0 font-mono text-[12px] text-primary [overflow-wrap:anywhere]">
                    {value}
                  </dd>
                </div>
              ))}
            </dl>
          )}

          <details className="group mt-3">
            <summary
              className={cn(
                "flex cursor-pointer list-none items-center gap-1.5 text-[12px] font-medium",
                "text-secondary-text hover:text-primary transition-colors [&::-webkit-details-marker]:hidden"
              )}
            >
              <ChevronDown
                size={13}
                aria-hidden="true"
                className="shrink-0 transition-transform group-open:rotate-180"
              />
              Technical Details
            </summary>
            <div className="mt-2 min-w-0">
              <div className="flex justify-end mb-1.5">
                <button
                  type="button"
                  onClick={handleCopy}
                  aria-label="Copy complete error"
                  className="inline-flex items-center gap-1.5 rounded-md border border-border-subtle bg-surface-1 px-2.5 py-1 text-[11.5px] font-medium text-secondary-text hover:text-primary transition-colors"
                >
                  {copied ? (
                    <Check size={12} className="text-success-text" aria-hidden="true" />
                  ) : (
                    <Copy size={12} aria-hidden="true" />
                  )}
                  {copied ? "Copied" : "Copy Error"}
                </button>
              </div>
              <pre className="max-h-40 overflow-y-auto overflow-x-hidden whitespace-pre-wrap break-words [overflow-wrap:anywhere] rounded-lg border border-border-subtle bg-surface-1 p-3 font-mono text-[11px] leading-relaxed text-secondary-text">
                {raw}
              </pre>
            </div>
          </details>
        </div>
      </div>
    </div>
  );
}
