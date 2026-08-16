import { FileText } from "lucide-react";
import type { Source } from "../../types/api";

export function SourceCard({ source }: { source: Source }) {
  return (
    <article className="rounded-md border border-[#cfd8cf] bg-white p-3 text-sm shadow-sm">
      <div className="flex items-start gap-2">
        <FileText aria-hidden className="mt-0.5 h-4 w-4 text-[#1f7a5a]" />
        <div>
          <h4 className="font-semibold text-slate-900">{source.document_name}</h4>
          <p className="text-slate-600">
            Page {source.page ?? "Unknown"}
            {source.section ? ` · ${source.section}` : ""}
          </p>
        </div>
      </div>
    </article>
  );
}

