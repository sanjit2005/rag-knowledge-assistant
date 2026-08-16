import { ArrowLeft } from "lucide-react";
import { useEffect, useState } from "react";
import { ChatWindow } from "../../components/chat/ChatWindow";
import { useAuth } from "../../context/AuthContext";
import { api } from "../../services/api";
import type { Conversation, Message } from "../../types/api";

export function ChatPage({ conversation, onBack }: { conversation: Conversation; onBack: () => void }) {
  const { token } = useAuth();
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    void api
      .listMessages(token, conversation.id)
      .then(setMessages)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load messages"));
  }, [conversation.id, token]);

  async function send(content: string) {
    if (!token) return;
    setLoading(true);
    setError(null);
    const optimistic: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content,
      created_at: new Date().toISOString(),
      sources: []
    };
    setMessages((current) => [...current, optimistic]);
    try {
      const response = await api.sendMessage(token, conversation.id, content);
      setMessages((current) => [...current, response.message]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send message");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#f6f8f3] p-4">
      <div className="mx-auto flex max-w-6xl flex-col gap-4">
        <header className="flex items-center justify-between">
          <button className="inline-flex items-center gap-2 rounded-md p-2 text-sm font-semibold text-slate-700 hover:bg-white" onClick={onBack}>
            <ArrowLeft aria-hidden className="h-4 w-4" />
            Dashboard
          </button>
          <h1 className="text-lg font-semibold text-slate-950">{conversation.title}</h1>
        </header>
        {error ? <p className="rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p> : null}
        <ChatWindow messages={messages} loading={loading} onSend={send} />
      </div>
    </main>
  );
}

