import React from "react";

const NODES = [
  { key: "repo", label: "Repository", sub: "scan · detect" },
  { key: "parser", label: "Parser", sub: "functions · routes" },
  { key: "embed", label: "Embedding", sub: "vectorize" },
  { key: "retrieve", label: "Retriever", sub: "semantic search" },
  { key: "answer", label: "Answer", sub: "grounded reply" },
];

/** Decorative pipeline motif for auth screens — colored purely by theme tokens. */
export default function NodeGraphAnimation() {
  return (
    <div className="relative w-full max-w-sm" aria-hidden="true">
      <svg viewBox="0 0 320 520" className="w-full h-auto">
        <defs>
          <pattern id="node-grid" width="24" height="24" patternUnits="userSpaceOnUse">
            <path d="M 24 0 L 0 0 0 24" fill="none" stroke="var(--border-subtle)" strokeWidth="1" />
          </pattern>
        </defs>
        <rect width="320" height="520" fill="url(#node-grid)" opacity="0.55" />

        {NODES.slice(0, -1).map((_, i) => (
          <line
            key={i}
            x1="40"
            y1={60 + i * 105 + 14}
            x2="40"
            y2={60 + (i + 1) * 105 - 14}
            stroke="var(--secondary)"
            strokeWidth="2"
            strokeDasharray="6 6"
            className="animate-flow-line"
            style={{ animationDelay: `${i * 0.3}s` }}
            opacity="0.55"
          />
        ))}

        {NODES.map((node, i) => {
          const cy = 60 + i * 105;
          return (
            <g key={node.key} style={{ animationDelay: `${i * 0.4}s` }}>
              <circle
                cx="40"
                cy={cy}
                r="9"
                fill="var(--accent)"
                className="animate-pulse-node"
                style={{ animationDelay: `${i * 0.4}s` }}
              />
              <circle cx="40" cy={cy} r="16" fill="none" stroke="var(--accent)" strokeWidth="1" opacity="0.3" />
              <text x="66" y={cy - 3} fill="var(--text-primary)" fontSize="15" fontWeight="600">
                {node.label}
              </text>
              <text
                x="66"
                y={cy + 16}
                fill="var(--text-faint)"
                fontSize="11.5"
                style={{ fontFamily: "var(--font-mono)" }}
              >
                {node.sub}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
