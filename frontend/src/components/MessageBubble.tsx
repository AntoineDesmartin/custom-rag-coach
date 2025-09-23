import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export default function MessageBubble({
  role,
  text,
}: {
  role: "user" | "assistant";
  text: string;
}) {
  const isUser = role === "user";
  return (
    <div className={`w-full flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={[
          "max-w-[78%] rounded-2xl px-5 py-4 shadow-sm border",
          isUser
            ? "bg-indigo-600 text-white border-indigo-600"
            : "bg-white text-zinc-900 border-zinc-200",
        ].join(" ")}
      >
        <div className="markdown text-[15px] leading-relaxed">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{text}</ReactMarkdown>
        </div>
      </div>
    </div>
  );
}
