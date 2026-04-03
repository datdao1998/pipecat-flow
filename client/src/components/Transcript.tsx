import { useEffect, useRef } from "react";
import { usePipecatConversation } from "@pipecat-ai/client-react";

export function Transcript() {
  const { messages } = usePipecatConversation();
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <section
      aria-label="Conversation transcript"
      className="mx-auto w-full max-w-xl overflow-y-auto rounded-lg border border-gray-200 bg-white p-4"
      style={{ maxHeight: "24rem" }}
    >
      {messages.length === 0 ? (
        <p className="text-center text-sm text-gray-400">
          No messages yet. Connect and start speaking.
        </p>
      ) : (
        <ol aria-live="polite" className="flex flex-col gap-3">
          {messages.map((msg, idx) => {
            const isUser = msg.role === "user";
            return (
              <li key={idx} className="flex flex-col gap-0.5">
                <span
                  className={`text-xs font-semibold ${isUser ? "text-blue-600" : "text-green-600"}`}
                >
                  {isUser ? "You" : "Agent"}
                </span>
                <p className="text-sm text-gray-800">{msg.content}</p>
              </li>
            );
          })}
        </ol>
      )}
      <div ref={bottomRef} aria-hidden="true" />
    </section>
  );
}
