import { FileText, Trash2 } from "lucide-react";
import type { DocumentRecord } from "../../types/api";

export function DocumentList({
  documents,
  onDelete
}: {
  documents: DocumentRecord[];
  onDelete: (id: string) => void;
}) {
  if (!documents.length) {
    return <p className="rounded-md border border-[#d7ddd5] bg-white p-4 text-sm text-slate-600">No documents uploaded yet.</p>;
  }

  return (
    <div className="grid gap-3">
      {documents.map((document) => (
        <article key={document.id} className="rounded-md border border-[#d7ddd5] bg-white p-4 shadow-sm">
          <div className="flex items-start justify-between gap-3">
            <div className="flex min-w-0 gap-3">
              <FileText aria-hidden className="mt-1 h-5 w-5 shrink-0 text-[#1f7a5a]" />
              <div className="min-w-0">
                <h3 className="truncate font-semibold text-slate-950">{document.original_filename}</h3>
                <p className="text-sm text-slate-600">
                  {document.file_type.toUpperCase()} · {(document.file_size / 1024).toFixed(1)} KB
                  {document.page_count ? ` · ${document.page_count} pages` : ""}
                </p>
                {document.processing_error ? <p className="mt-2 text-sm text-red-700">{document.processing_error}</p> : null}
              </div>
            </div>
            <div className="flex items-center gap-2">
              <span className="rounded-md bg-[#edf7f0] px-2 py-1 text-xs font-semibold text-[#1f7a5a]">
                {document.processing_status}
              </span>
              <button
                className="rounded-md p-2 text-slate-500 hover:bg-red-50 hover:text-red-700"
                onClick={() => onDelete(document.id)}
                title="Delete document"
              >
                <Trash2 aria-hidden className="h-4 w-4" />
              </button>
            </div>
          </div>
        </article>
      ))}
    </div>
  );
}

