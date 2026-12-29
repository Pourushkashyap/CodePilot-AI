import { useCallback, useEffect, useRef, useState } from "react";
import { chatApi } from "../../services/api/chat.api.js";
import { isAbortError, toUserMessage } from "../../services/api/errors.js";

let localCounter = 0;

function patchMessage(messages, id, patch) {
  const index = messages.findIndex((m) => m.id === id);
  if (index < 0) return messages;
  const updated = [...messages];
  updated[index] = patch(updated[index]);
  return updated;
}

/**
 * Owns the streaming lifecycle for one project thread.
 * Preserves the backend SSE protocol via chatApi.stream; adds
 * AbortController cancellation and stream-id guarding so late chunks
 * from a superseded request can't corrupt the visible thread.
 */
export function useChatStream({ projectId, setMessages, onSourcesReceived }) {
  const [asking, setAsking] = useState(false);
  const abortRef = useRef(null);
  const askingRef = useRef(false);
  const sequenceRef = useRef(0);

  const stop = useCallback(() => {
    abortRef.current?.abort();
  }, []);

  // Abort playback if the workspace unmounts mid-stream.
  useEffect(() => () => abortRef.current?.abort(), []);

  const send = useCallback(
    async (question) => {
      if (!projectId || askingRef.current) return;
      const controller = new AbortController();
      abortRef.current = controller;
      const sequence = ++sequenceRef.current;
      const assistantId = `stream-${Date.now()}-${++localCounter}`;

      askingRef.current = true;
      setAsking(true);
      setMessages((prev) => [
        ...prev,
        { id: `local-user-${assistantId}`, role: "user", content: question },
        { id: assistantId, role: "assistant", content: "", streaming: true },
      ]);

      const isCurrent = () => sequence === sequenceRef.current;

      try {
        await chatApi.stream(projectId, question, {
          signal: controller.signal,
          onChunk: (chunk) => {
            if (!isCurrent()) return;
            setMessages((prev) =>
              patchMessage(prev, assistantId, (m) => ({ ...m, content: m.content + chunk }))
            );
          },
          onSources: (sources) => {
            if (!isCurrent()) return;
            setMessages((prev) =>
              patchMessage(prev, assistantId, (m) => ({ ...m, sources }))
            );
            onSourcesReceived?.(sources, assistantId);
          },
        });

        if (isCurrent()) {
          setMessages((prev) =>
            patchMessage(prev, assistantId, (m) => ({ ...m, streaming: false }))
          );
        }
      } catch (err) {
        if (!isCurrent()) return;
        if (isAbortError(err)) {
          setMessages((prev) =>
            patchMessage(prev, assistantId, (m) => ({ ...m, streaming: false, stopped: true }))
          );
        } else {
          const message = toUserMessage(err, "Streaming failed.");
          setMessages((prev) =>
            patchMessage(prev, assistantId, (m) => ({
              ...m,
              streaming: false,
              content: m.content ? `${m.content}\n\n${message}` : message,
            }))
          );
        }
      } finally {
        if (isCurrent()) {
          askingRef.current = false;
          setAsking(false);
          abortRef.current = null;
        }
      }
    },
    [projectId, setMessages, onSourcesReceived]
  );

  return { asking, send, stop };
}
