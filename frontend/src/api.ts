const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function askOnce(question: string) {
  const res = await fetch(`${API}/chat`, {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({ question }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json() as Promise<{ answer: string; sources: any[] }>;
}

export function streamAnswer(question: string, onDelta: (t: string) => void, onDone: (payload: any) => void) {
  const url = new URL(`${API}/chat/stream`);
  url.searchParams.set("question", question);

  const es = new EventSource(url.toString());
  es.onmessage = (ev) => {
    try {
      const data = JSON.parse(ev.data);
      if (data.delta) onDelta(data.delta);
      if (data.done) { onDone(data); es.close(); }
    } catch {}
  };
  es.onerror = () => { es.close(); };
  return () => es.close();
}
