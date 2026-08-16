import { Send } from "lucide-react";
import { useState } from "react";
import { Button } from "../ui/Button";
import { SourceCard } from "../sources/SourceCard";
import type { Message } from "../../types/api";

export function ChatWindow({
  messages,
  loading,
  onSend
}: {
  messages: Message[];
  loading: boolean;
  onSend: (content: string) => Promise<void>;
}) {
  const [content, setContent] = useState("");

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    const trimmed = content.trim();
    if (!trimmed) return;
    setContent("");
    await onSend(trimmed);
  }

  return (
    <section className="flex min-h-[560px] flex-1 flex-col rounded-md border border-[#d7ddd5] bg-white">
      <div className="flex-1 space-y-4 overflow-y-auto p-4">
        {messages.length === 0 ? (
          <div className="grid h-full place-items-center text-center text-slate-600">
            <p>Ask a question once your documents are processed.</p>
          </div>
        ) : (
          messages.map((message) => (
            <article key={message.id} className={message.role === "user" ? "ml-auto max-w-2xl" : "mr-auto max-w-3xl"}>
              <div
                className={`rounded-md px-4 py-3 text-sm leading-6 ${
                  message.role === "user" ? "bg-[#1f7a5a] text-white" : "bg-[#f6f8f3] text-slate-900"
                }`}
              >
                {message.content}
              </div>
              {message.sources.length ? (
                <div className="mt-2 grid gap-2 sm:grid-cols-2">
                  {message.sources.map((source) => (
                    <SourceCard key={`${source.chunk_id}-${source.document_name}`} source={source} />
                  ))}
                </div>
              ) : null}
            </article>
          ))
        )}
      </div>
      <form className="flex gap-2 border-t border-[#d7ddd5] p-3" onSubmit={submit}>
        <textarea
          className="min-h-11 flex-1 resize-none rounded-md border border-[#cfd8cf] px-3 py-2 text-sm"
          value={content}
          onChange={(event) => setContent(event.target.value)}
          placeholder="Ask about your documents"
        />
        <Button disabled={loading || !content.trim()} type="submit" title="Send message">
          <Send aria-hidden className="h-4 w-4" />
          Send
        </Button>
      </form>
    </section>
  );
}

