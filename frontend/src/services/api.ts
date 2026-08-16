import type { AnswerResponse, Conversation, DocumentRecord, Message, User } from "../types/api";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

type RequestOptions = RequestInit & { token?: string | null };

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.token) {
    headers.set("Authorization", `Bearer ${options.token}`);
  }
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(error?.detail?.message ?? "Request failed");
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export const api = {
  register: (email: string, password: string) =>
    request<{ access_token: string }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password })
    }),
  login: (email: string, password: string) =>
    request<{ access_token: string }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password })
    }),
  me: (token: string) => request<User>("/api/auth/me", { token }),
  listDocuments: (token: string) => request<DocumentRecord[]>("/api/documents", { token }),
  uploadDocument: (token: string, file: File) => {
    const body = new FormData();
    body.append("file", file);
    return request<DocumentRecord>("/api/documents", { method: "POST", token, body });
  },
  deleteDocument: (token: string, id: string) =>
    request<void>(`/api/documents/${id}`, { method: "DELETE", token }),
  listConversations: (token: string) => request<Conversation[]>("/api/conversations", { token }),
  createConversation: (token: string, title = "New conversation") =>
    request<Conversation>("/api/conversations", {
      method: "POST",
      token,
      body: JSON.stringify({ title })
    }),
  listMessages: (token: string, id: string) =>
    request<Message[]>(`/api/conversations/${id}/messages`, { token }),
  sendMessage: (token: string, id: string, content: string) =>
    request<AnswerResponse>(`/api/conversations/${id}/messages`, {
      method: "POST",
      token,
      body: JSON.stringify({ content })
    })
};

