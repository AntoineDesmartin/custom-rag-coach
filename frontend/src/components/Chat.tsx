import { useEffect, useRef, useState } from "react";
import MessageBubble from "./MessageBubble";
import ChatInput from "./ChatInput";
import { streamAnswer } from "../api";

type Msg = { role: "user" | "assistant"; text: string };

function TypingDots() {
  return (
    <span className="ml-2 inline-flex items-center gap-1">
      <span className="h-1 w-1 animate-bounce rounded-full bg-zinc-400 [animation-delay:-0.2s]" />
      <span className="h-1 w-1 animate-bounce rounded-full bg-zinc-400 [animation-delay:-0.1s]" />
      <span className="h-1 w-1 animate-bounce rounded-full bg-zinc-400" />
    </span>
  );
}

export default function Chat() {
  const [msgs, setMsgs] = useState<Msg[]>([
    { role: "assistant", text: "Hi! Ask me anything about nutrition." },
  ]);
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [msgs, loading]);

  const send = (q: string) => {
    setMsgs((m) => [...m, { role: "user", text: q }, { role: "assistant", text: "" }]);
    setLoading(true);

    streamAnswer(
      q,
      (delta) => {
        setMsgs((m) => {
          const copy = [...m];
          const last = copy[copy.length - 1];
          copy[copy.length - 1] = { ...last, text: (last.text || "") + delta };
          return copy;
        });
      },
      () => setLoading(false) 
    );
  };

  return (
    <div className="mx-auto flex h-[78vh] max-w-3xl flex-col">
      <div className="flex-1 overflow-y-auto rounded-2xl border bg-white p-4 shadow-sm">
        {msgs.map((m, i) => (
          <MessageBubble key={i} role={m.role} text={m.text} />
        ))}
        {loading && (
          <div className="mb-2 text-xs text-zinc-500">
            Thinking <TypingDots />
          </div>
        )}
        <div ref={bottomRef} />
      </div>
      <ChatInput onSend={send} loading={loading} />
    </div>
  );
}
