import React from "react";

const NODES = [
  { key: "repo", label: "Repository", sub: "scan · detect" },
  { key: "parser", label: "Parser", sub: "functions · routes" },
  { key: "embed", label: "Embedding", sub: "vectorize" },
  { key: "retrieve", label: "Retriever", sub: "semantic search" },
  { key: "answer", label: "Answer", sub: "grounded reply" },
];

export default function NodeGraphAnimation() {
  return (
    <div className="relative w-full max-w-sm">
      <svg viewBox="0 0 320 520" className="w-full h-auto" aria-hidden="true">
        <defs>
          <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
            <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#1C2934" strokeWidth="1" />
          </pattern>
        </defs>
        <rect width="320" height="520" fill="url(#grid)" opacity="0.6" />

        {NODES.slice(0, -1).map((_, i) => {
          const y1 = 60 + i * 105 + 14;
          const y2 = 60 + (i + 1) * 105 - 14;
          return (
            <line
              key={i}
              x1="40"
              y1={y1}
              x2="40"
              y2={y2}
              stroke="#3FA9A0"
              strokeWidth="2"
              strokeDasharray="6 6"
              className="animate-flowLine"
              style={{ animationDelay: `${i * 0.3}s` }}
              opacity="0.55"
            />
          );
        })}

        {NODES.map((node, i) => {
          const cy = 60 + i * 105;
          return (
            <g key={node.key} style={{ animationDelay: `${i * 0.4}s` }}>
              <circle
                cx="40"
                cy={cy}
                r="9"
                fill="#E8A33D"
                className="animate-pulseNode"
                style={{ animationDelay: `${i * 0.4}s` }}
              />
              <circle cx="40" cy={cy} r="16" fill="none" stroke="#E8A33D" strokeWidth="1" opacity="0.25" />
              <text x="66" y={cy - 3} fill="#EDEFF1" fontSize="15" fontFamily="'Space Grotesk', sans-serif" fontWeight="600">
                {node.label}
              </text>
              <text x="66" y={cy + 16} fill="#5B6773" fontSize="11.5" fontFamily="'JetBrains Mono', monospace">
                {node.sub}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
