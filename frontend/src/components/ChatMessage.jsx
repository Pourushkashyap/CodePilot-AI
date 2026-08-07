import React from "react";
import ReactMarkdown from "react-markdown";
import { FileCode2, Compass, Crosshair, MessageCircle } from "lucide-react";

export default function ChatMessage({
  role,
  content,
  intent,
  sources,
  streaming,
}) {
  const isUser = role === "user";

  if (isUser) {
    return (
      <div className="flex justify-end animate-fadeUp">
        <div className="max-w-[75%] bg-amber-soft border border-amber/25 rounded-2xl rounded-tr-md px-4 py-2.5">
          <p className="text-[14px] text-ink leading-relaxed">{content}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex justify-start animate-fadeUp">
      <div className="max-w-[85%] w-full">
       
          {intent && intent !== "casual" && (
            <div className="flex items-center gap-1.5 mb-2 ml-1">
              {intent === "broad" ? (
                <Compass size={12} className="text-teal" />
              ) : (
                <Crosshair size={12} className="text-teal" />
              )}
              <span className="text-[10.5px] uppercase tracking-wide text-teal font-mono font-medium">
                {intent === "broad" ? "Project overview" : "Targeted answer"}
              </span>
            </div>
          )}

        <div className="bg-panel border border-hairline rounded-2xl rounded-tl-md px-4 py-3">
          <div className="prose-chat text-[14px] text-ink">
    <ReactMarkdown>{content}</ReactMarkdown>

    {streaming && (
        <span className="inline-block ml-1 animate-pulse">
            ▌
        </span>
    )}
</div>
        </div>

        {sources && sources.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-2 ml-1">
            {sources.map((s, i) => (
              <div
                key={i}
                className="flex items-center gap-1.5 bg-panel border border-hairline rounded-md px-2 py-1 text-[11px]"
                title={s.file}
              >
                <FileCode2 size={11} className="text-faint shrink-0" />
                <span className="font-mono text-muted truncate max-w-[160px]">{s.name}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
