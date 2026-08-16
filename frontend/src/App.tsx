import { useState } from "react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { DashboardPage } from "./pages/Dashboard/DashboardPage";
import { ChatPage } from "./pages/Chat/ChatPage";
import { LoginPage } from "./pages/Login/LoginPage";
import type { Conversation } from "./types/api";

function AppShell() {
  const { token, loading } = useAuth();
  const [conversation, setConversation] = useState<Conversation | null>(null);

  if (loading) {
    return <main className="grid min-h-screen place-items-center bg-[#f6f8f3] text-slate-700">Loading</main>;
  }
  if (!token) {
    return <LoginPage />;
  }
  if (conversation) {
    return <ChatPage conversation={conversation} onBack={() => setConversation(null)} />;
  }
  return <DashboardPage onOpenChat={setConversation} />;
}

export default function App() {
  return (
    <AuthProvider>
      <AppShell />
    </AuthProvider>
  );
}

