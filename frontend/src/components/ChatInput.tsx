import { useState } from "react";

export default function ChatInput({
  onSend,
  loading,
}: {
  onSend: (q: string) => void;
  loading: boolean;
}) {
  const [q, setQ] = useState("");

  const submit = () => {
    const t = q.trim();
    if (!t || loading) return;
    onSend(t);
    setQ("");
  };

  return (
    <div className="sticky bottom-2 mt-3">
      <div className="flex items-center gap-2 rounded-2xl border bg-white p-2 shadow-sm">
        <input
          className="flex-1 rounded-xl px-3 py-2 text-[15px] outline-none placeholder:text-zinc-400"
          placeholder="Ask something…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && submit()}
        />
        <button
          onClick={submit}
          disabled={!q.trim() || loading}
          className="rounded-xl bg-green-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          {loading ? "Sending…" : "Send"}
        </button>
      </div>
      <p className="mt-1 pl-1 text-xs text-zinc-500">
        Press <kbd className="rounded border px-1">Enter</kbd> to send
      </p>
    </div>
  );
}
