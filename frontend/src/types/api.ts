export type User = {
  id: string;
  email: string;
};

export type DocumentRecord = {
  id: string;
  filename: string;
  original_filename: string;
  file_type: string;
  file_size: number;
  processing_status: "uploaded" | "processing" | "processed" | "failed";
  processing_error?: string | null;
  page_count?: number | null;
  created_at: string;
  updated_at: string;
};

export type Conversation = {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
};

export type Source = {
  document_id?: string | null;
  document_name: string;
  page?: number | null;
  section?: string | null;
  chunk_id?: string | null;
  score?: number | null;
};

export type Message = {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  created_at: string;
  sources: Source[];
};

export type AnswerResponse = {
  message: Message;
  answer: string;
  sources: Source[];
};

