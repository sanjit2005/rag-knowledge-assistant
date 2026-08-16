import { LogOut, MessageSquarePlus } from "lucide-react";
import { useEffect, useState } from "react";
import { DocumentList } from "../../components/documents/DocumentList";
import { DocumentUpload } from "../../components/documents/DocumentUpload";
import { Button } from "../../components/ui/Button";
import { useAuth } from "../../context/AuthContext";
import { api } from "../../services/api";
import type { Conversation, DocumentRecord } from "../../types/api";

export function DashboardPage({ onOpenChat }: { onOpenChat: (conversation: Conversation) => void }) {
  const { token, user, signOut } = useAuth();
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function refresh() {
    if (!token) return;
    const [docs, convos] = await Promise.all([api.listDocuments(token), api.listConversations(token)]);
    setDocuments(docs);
    setConversations(convos);
  }

  useEffect(() => {
    void refresh().catch((err) => setError(err instanceof Error ? err.message : "Failed to load dashboard"));
  }, [token]);

  async function createConversation() {
    if (!token) return;
    const conversation = await api.createConversation(token, "Document questions");
    onOpenChat(conversation);
  }

  return (
    <main className="min-h-screen bg-[#f6f8f3]">
      <header className="border-b border-[#d7ddd5] bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between p-4">
          <div>
            <h1 className="text-xl font-semibold text-slate-950">Knowledge Assistant</h1>
            <p className="text-sm text-slate-600">{user?.email}</p>
          </div>
          <button className="rounded-md p-2 text-slate-600 hover:bg-slate-100" onClick={signOut} title="Sign out">
            <LogOut aria-hidden className="h-5 w-5" />
          </button>
        </div>
      </header>
      <div className="mx-auto grid max-w-6xl gap-5 p-4 lg:grid-cols-[1fr_320px]">
        <section className="space-y-4">
          <DocumentUpload
            onUpload={async (file) => {
              if (!token) return;
              await api.uploadDocument(token, file);
              await refresh();
            }}
          />
          {error ? <p className="rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p> : null}
          <DocumentList
            documents={documents}
            onDelete={(id) => {
              if (!token) return;
              void api.deleteDocument(token, id).then(refresh);
            }}
          />
        </section>
        <aside className="space-y-3">
          <Button className="w-full" onClick={createConversation}>
            <MessageSquarePlus aria-hidden className="h-4 w-4" />
            New Chat
          </Button>
          <div className="rounded-md border border-[#d7ddd5] bg-white p-3">
            <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-600">Conversations</h2>
            <div className="grid gap-2">
              {conversations.length ? (
                conversations.map((conversation) => (
                  <button key={conversation.id} className="rounded-md border border-[#d7ddd5] p-3 text-left text-sm hover:bg-[#f6f8f3]" onClick={() => onOpenChat(conversation)}>
                    {conversation.title}
                  </button>
                ))
              ) : (
                <p className="text-sm text-slate-600">No conversations yet.</p>
              )}
            </div>
          </div>
        </aside>
      </div>
    </main>
  );
}

