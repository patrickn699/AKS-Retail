import { useState } from "react";

export default function AuthPanel() {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const payload = mode === "register" ? form : { email: form.email, password: form.password };
      const response = await fetch(`/api/auth/${mode}`, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(typeof data.detail === "string" ? data.detail : "Authentication failed");
      }
      // FastAPI has set the HttpOnly session cookie. Reloading checks /auth/me.
      window.location.replace("/products");
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <main>
      <h1>Ordering Application</h1>
      <form onSubmit={submit}>
        <h2>{mode === "login" ? "Sign in" : "Create account"}</h2>
        {mode === "register" && (
          <label>Name <input required maxLength={150} autoComplete="name" value={form.name}
            onChange={e => setForm({ ...form, name: e.target.value })} /></label>
        )}
        <label>Email <input type="email" required autoComplete="email" value={form.email}
          onChange={e => setForm({ ...form, email: e.target.value })} /></label>
        <label>Password <input type="password" required minLength={mode === "register" ? 12 : undefined}
          autoComplete={mode === "register" ? "new-password" : "current-password"}
          value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} /></label>
        <button disabled={busy} type="submit">{busy ? "Please wait..." : mode === "login" ? "Login" : "Register"}</button>
        <button type="button" onClick={() => { setError(""); setMode(mode === "login" ? "register" : "login"); }}>
          {mode === "login" ? "Create an account" : "Already registered? Sign in"}
        </button>
      </form>
      {error && <p role="alert">{error}</p>}
    </main>
  );
}
