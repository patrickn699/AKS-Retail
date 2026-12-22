import { useState } from "react";
import "./AuthPanel.css";

export default function AuthPanel() {
  // Authentication mode: login or register
  const [mode, setMode] = useState("login");

  // Form data
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: ""
  });

  // UI states
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  // Handle form submission
  async function submit(event) {
    event.preventDefault();

    setBusy(true);
    setError("");

    try {
      // Preserve existing request payload structure
      const payload =
        mode === "register"
          ? form
          : {
              email: form.email,
              password: form.password
            };

      // Existing authentication API
      const response = await fetch(`/api/auth/${mode}`, {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      // Handle authentication failures
      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Authentication failed"
        );
      }

      // Existing redirect behavior preserved
      // FastAPI sets the HttpOnly session cookie
      window.location.replace("/products");

    } catch (err) {
      console.error("Authentication error:", err);

      setError(
        err instanceof Error
          ? err.message
          : "Authentication failed"
      );

      setBusy(false);
    }
  }

  // Switch between login and registration
  function switchMode() {
    setError("");
    setShowPassword(false);

    setMode(
      mode === "login" ? "register" : "login"
    );
  }

  return (
    <main className="auth-container">

      <div className="auth-card">

        {/* =========================
            APPLICATION BRANDING
        ========================= */}

        <div className="auth-brand">

          <div className="auth-logo">
            🛍️
          </div>

          <h1>Ordering App</h1>

          <p>
            Your favorite products, one click away.
          </p>

        </div>

        {/* =========================
            FORM HEADER
        ========================= */}

        <div className="auth-form-header">

          <h2>
            {mode === "login"
              ? "Welcome back!"
              : "Create your account"}
          </h2>

          <p>
            {mode === "login"
              ? "Sign in to continue shopping."
              : "Join us and start exploring products."}
          </p>

        </div>

        {/* =========================
            AUTHENTICATION FORM
        ========================= */}

        <form
          onSubmit={submit}
          className="auth-form"
        >

          {/* NAME: REGISTRATION ONLY */}

          {mode === "register" && (

            <div className="form-group">

              <label htmlFor="auth-name">
                Full Name
              </label>

              <input
                id="auth-name"
                type="text"
                placeholder="Enter your full name"
                required
                maxLength={150}
                autoComplete="name"
                value={form.name}
                disabled={busy}
                onChange={(e) =>
                  setForm({
                    ...form,
                    name: e.target.value
                  })
                }
              />

            </div>

          )}

          {/* EMAIL FIELD */}

          <div className="form-group">

            <label htmlFor="auth-email">
              Email Address
            </label>

            <input
              id="auth-email"
              type="email"
              placeholder="you@example.com"
              required
              autoComplete="email"
              value={form.email}
              disabled={busy}
              onChange={(e) =>
                setForm({
                  ...form,
                  email: e.target.value
                })
              }
            />

          </div>

          {/* PASSWORD FIELD */}

          <div className="form-group">

            <label htmlFor="auth-password">
              Password
            </label>

            <div className="password-wrapper">

              <input
                id="auth-password"
                type={
                  showPassword
                    ? "text"
                    : "password"
                }
                placeholder="Enter your password"
                required
                minLength={
                  mode === "register"
                    ? 12
                    : undefined
                }
                autoComplete={
                  mode === "register"
                    ? "new-password"
                    : "current-password"
                }
                value={form.password}
                disabled={busy}
                onChange={(e) =>
                  setForm({
                    ...form,
                    password: e.target.value
                  })
                }
              />

              {/* Show / Hide Password */}

              <button
                type="button"
                className="password-toggle"
                onClick={() =>
                  setShowPassword(!showPassword)
                }
                aria-label={
                  showPassword
                    ? "Hide password"
                    : "Show password"
                }
                aria-pressed={showPassword}
                disabled={busy}
              >
                {showPassword ? "Hide" : "Show"}
              </button>

            </div>

            {/* Password hint */}

            {mode === "register" && (

              <small className="password-hint">
                Use at least 12 characters.
              </small>

            )}

          </div>

          {/* =========================
              ERROR MESSAGE
          ========================= */}

          {error && (

            <div
              className="auth-alert"
              role="alert"
            >
              {error}
            </div>

          )}

          {/* =========================
              SUBMIT BUTTON
          ========================= */}

          <button
            className="auth-submit"
            type="submit"
            disabled={busy}
          >

            {busy && (
              <span className="button-spinner" />
            )}

            {busy
              ? "Please wait..."
              : mode === "login"
                ? "Sign In"
                : "Create Account"}

          </button>

        </form>

        {/* =========================
            SWITCH LOGIN / REGISTER
        ========================= */}

        <div className="auth-footer">

          <p>
            {mode === "login"
              ? "Don't have an account?"
              : "Already have an account?"}
          </p>

          <button
            type="button"
            className="auth-switch"
            onClick={switchMode}
            disabled={busy}
          >
            {mode === "login"
              ? "Create an account"
              : "Sign in instead"}
          </button>

        </div>

      </div>

      {/* =========================
          PAGE FOOTER
      ========================= */}

      <div className="auth-bottom-text">
        Ordering Application
      </div>

    </main>
  );
}