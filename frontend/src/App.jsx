import React, { useEffect, useState } from "react";

import AuthPanel from "./AuthPanel";
import Storefront from "./Storefront";

import "./App.css";

// TEMPORARY: Enable only in an isolated local development environment
const DEV_AUTH_BYPASS = true;

const DEV_USER = {
  name: "Dev User",
  email: "dev@example.com"
};

export default function App() {

  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(true);
  const [error, setError] = useState("");

  // Check existing authentication session
  useEffect(() => {

    // Skip authentication when development bypass is enabled
    if (DEV_AUTH_BYPASS) {
      setUser(DEV_USER);
      setChecking(false);
      setError("");
      return;
    }

    let active = true;

    async function checkSession() {

      try {

        const response = await fetch("/api/auth/me", {
          credentials: "same-origin"
        });

        if (response.status === 401) {

          if (active) {
            setUser(null);
          }

          return;
        }

        if (!response.ok) {
          throw new Error(
            "Authentication service is temporarily unavailable."
          );
        }

        const data = await response.json();

        if (active) {
          setUser(data.user);
          setError("");
        }

      } catch (err) {

        console.error("Session check failed:", err);

        if (active) {
          setUser(null);
          setError(
            "Authentication service is temporarily unavailable."
          );
        }

      } finally {

        if (active) {
          setChecking(false);
        }

      }
    }

    checkSession();

    return () => {
      active = false;
    };

  }, []);


  // Existing logout functionality preserved
  async function logout() {

    setError("");

    try {

      const tokenResponse = await fetch("/api/auth/csrf", {
        method: "POST",
        credentials: "same-origin"
      });

      if (!tokenResponse.ok) {
        throw new Error("Unable to validate logout");
      }

      const { csrfToken } = await tokenResponse.json();

      const response = await fetch("/api/auth/logout", {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "X-CSRF-Token": csrfToken
        }
      });

      if (!response.ok) {
        throw new Error("Logout failed");
      }

      window.location.replace("/login");

    } catch (err) {

      console.error("Logout error:", err);

      setError(
        "Unable to log out. Please try again."
      );

    }
  }


  // Modern loading screen
  if (checking) {

    return (
      <main className="loading-screen">

        <div className="loading-content">

          <div className="loading-spinner"></div>

          <h2>Ordering App</h2>

          <p>Preparing your shopping experience...</p>

        </div>

      </main>
    );
  }


  // Authentication service unavailable
  if (error && !user) {

    return (
      <div className="auth-page">

        <div className="auth-error" role="alert">
          {error}
        </div>

        <AuthPanel />

      </div>
    );
  }


  // Unauthenticated user
  if (!user) {

    if (window.location.pathname !== "/login") {
      window.history.replaceState({}, "", "/login");
    }

    return (
      <div className="auth-page">
        <AuthPanel />
      </div>
    );
  }


  // Redirect authenticated users to products
  if (
    window.location.pathname === "/login" ||
    window.location.pathname === "/"
  ) {

    window.history.replaceState(
      {},
      "",
      "/products"
    );

  }


  // Main application layout
  return (

    <div className="app-shell">

      <header className="app-header">

        <div className="header-container">

          {/* Application branding */}
          <div className="app-brand">

            <div className="brand-icon">
              🛍️
            </div>

            <div className="brand-text">

              <h1>Ordering App</h1>

              <span>Your shopping destination</span>

            </div>

          </div>


          {/* User information and logout */}
          <div className="header-actions">

            <div className="user-info">

              <span className="welcome-label">
                Welcome back
              </span>

              <span className="user-name">
                {user.name}
              </span>

            </div>

            {!DEV_AUTH_BYPASS && (
              <button
                className="logout-button"
                onClick={logout}
                type="button"
              >
                Logout
              </button>
            )}

          </div>

        </div>

      </header>


      {/* Main application content */}
      <main className="app-main">

        {error && (
          <div className="app-error" role="alert">
            {error}
          </div>
        )}

        <Storefront user={user} />

      </main>

    </div>

  );
}