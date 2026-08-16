import { Upload } from "lucide-react";
import { useRef, useState } from "react";
import { Button } from "../ui/Button";

export function DocumentUpload({ onUpload }: { onUpload: (file: File) => Promise<void> }) {
  const [dragging, setDragging] = useState(false);
  const [busy, setBusy] = useState(false);
  const inputRef = useRef<HTMLInputElement | null>(null);

  async function submit(file: File | undefined) {
    if (!file) return;
    setBusy(true);
    try {
      await onUpload(file);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section
      className={`rounded-md border border-dashed p-5 ${dragging ? "border-[#1f7a5a] bg-[#edf7f0]" : "border-[#cfd8cf] bg-white"}`}
      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        void submit(event.dataTransfer.files[0]);
      }}
    >
      <input
        ref={inputRef}
        className="hidden"
        type="file"
        accept=".pdf,.docx,.txt"
        onChange={(event) => void submit(event.target.files?.[0])}
      />
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-base font-semibold text-slate-950">Documents</h2>
          <p className="text-sm text-slate-600">Upload PDF, DOCX, or TXT files for grounded answers.</p>
        </div>
        <Button disabled={busy} onClick={() => inputRef.current?.click()}>
          <Upload aria-hidden className="h-4 w-4" />
          {busy ? "Processing" : "Upload"}
        </Button>
      </div>
    </section>
  );
}

