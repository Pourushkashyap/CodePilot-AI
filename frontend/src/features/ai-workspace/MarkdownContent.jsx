import React, { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeHighlight from "rehype-highlight";
import { Check, Copy } from "lucide-react";

function extractText(node) {
  if (node == null || typeof node === "boolean") return "";
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(extractText).join("");
  return extractText(node?.props?.children);
}

function CopyCodeButton({ text }) {
  const [copied, setCopied] = useState(false);
  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    } catch {
      /* clipboard unavailable */
    }
  }
  return (
    <button
      type="button"
      onClick={copy}
      aria-label="Copy code"
      className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-[11px] font-medium transition-opacity hover:opacity-100 opacity-80"
      style={{ color: "var(--code-text)" }}
    >
      {copied ? <Check size={12} /> : <Copy size={12} />}
      {copied ? "Copied" : "Copy"}
    </button>
  );
}

function CodeBlock({ children }) {
  const codeElement = Array.isArray(children) ? children[0] : children;
  const language =
    codeElement?.props?.className?.replace("language-", "") || "code";
  const text = extractText(codeElement?.props?.children).replace(/\n$/, "");

  return (
    <div className="rounded-xl overflow-hidden border border-border-subtle my-3 bg-code-bg">
      <div
        className="flex items-center justify-between px-3 py-1.5 border-b"
        style={{ background: "var(--surface-2)", borderColor: "var(--border-subtle)" }}
      >
        <span className="font-mono text-[11px] uppercase tracking-wide" style={{ color: "var(--code-text)" }}>
          {language}
        </span>
        <CopyCodeButton text={text} />
      </div>
      <pre className="overflow-x-auto p-3.5 font-mono text-[12.5px] leading-relaxed m-0">
        {children}
      </pre>
    </div>
  );
}

const components = {
  pre: CodeBlock,
  a: ({ href, children }) => (
    <a href={href} target="_blank" rel="noreferrer noopener">
      {children}
    </a>
  ),
};

/** GFM markdown (tables, task lists) + token-highlighted code with copy buttons. */
export default function MarkdownContent({ content }) {
  return (
    <div className="prose-chat">
      <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeHighlight]} components={components}>
        {content}
      </ReactMarkdown>
    </div>
  );
}
