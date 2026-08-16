import { BookOpenCheck } from "lucide-react";
import { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { Button } from "../../components/ui/Button";

export function LoginPage() {
  const { signIn } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await signIn(email, password, mode);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-[#f6f8f3] p-4">
      <form className="w-full max-w-md rounded-md border border-[#d7ddd5] bg-white p-6 shadow-sm" onSubmit={submit}>
        <div className="mb-6 flex items-center gap-3">
          <BookOpenCheck aria-hidden className="h-8 w-8 text-[#1f7a5a]" />
          <div>
            <h1 className="text-xl font-semibold text-slate-950">RAG Knowledge Assistant</h1>
            <p className="text-sm text-slate-600">{mode === "login" ? "Sign in to continue." : "Create your workspace."}</p>
          </div>
        </div>
        <div className="mb-4 grid grid-cols-2 rounded-md border border-[#d7ddd5] p-1">
          <button type="button" className={`rounded px-3 py-2 text-sm ${mode === "login" ? "bg-[#1f7a5a] text-white" : ""}`} onClick={() => setMode("login")}>
            Login
          </button>
          <button type="button" className={`rounded px-3 py-2 text-sm ${mode === "register" ? "bg-[#1f7a5a] text-white" : ""}`} onClick={() => setMode("register")}>
            Register
          </button>
        </div>
        <label className="mb-3 block text-sm font-medium text-slate-800">
          Email
          <input className="mt-1 w-full rounded-md border border-[#cfd8cf] px-3 py-2" value={email} onChange={(event) => setEmail(event.target.value)} type="email" required />
        </label>
        <label className="mb-4 block text-sm font-medium text-slate-800">
          Password
          <input className="mt-1 w-full rounded-md border border-[#cfd8cf] px-3 py-2" value={password} onChange={(event) => setPassword(event.target.value)} type="password" required minLength={8} />
        </label>
        {error ? <p className="mb-4 rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p> : null}
        <Button className="w-full" disabled={busy}>
          {busy ? "Working" : mode === "login" ? "Login" : "Register"}
        </Button>
      </form>
    </main>
  );
}

