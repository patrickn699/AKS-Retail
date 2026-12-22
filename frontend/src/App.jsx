import React, { useEffect, useState } from "react";

import AuthPanel from "./AuthPanel";
import Storefront from "./Storefront";

export default function App() {

  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(true);
  const [error, setError] = useState("");

  // Check whether the user already has a valid session
  useEffect(() => {

    let active = true;

    async function checkSession() {

      try {

        const response = await fetch("/api/auth/me", {
          credentials: "same-origin"
        });

        // No valid session
        if (response.status === 401) {

          if (active) {
            setUser(null);
          }

          return;
        }

        // Authentication service unavailable
        if (!response.ok) {
          throw new Error(
            "Authentication service is temporarily unavailable."
          );
        }

        // Existing session found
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


  // Logout function
  async function logout() {

    setError("");

    try {

      // Obtain CSRF token
      const tokenResponse = await fetch("/api/auth/csrf", {
        method: "POST",
        credentials: "same-origin"
      });

      if (!tokenResponse.ok) {
        throw new Error("Unable to validate logout");
      }

      const { csrfToken } = await tokenResponse.json();

      // Invalidate server-side session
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

      // Redirect to login page
      window.location.replace("/login");

    } catch (err) {

      console.error("Logout error:", err);

      setError(
        "Unable to log out. Please try again."
      );

    }
  }


  // Wait for initial session verification
  if (checking) {

    return (
      <main>
        <h2>Checking session...</h2>
      </main>
    );

  }


  // Authentication service unavailable
  // Still display login page, never the storefront
  if (error && !user) {

    return (
      <>
        <div role="alert" style={{
          padding: "12px",
          backgroundColor: "#fff3cd",
          color: "#856404",
          textAlign: "center"
        }}>
          {error}
        </div>

        <AuthPanel />
      </>
    );

  }


  // User is not authenticated
  if (!user) {

    if (window.location.pathname !== "/login") {
      window.history.replaceState({}, "", "/login");
    }

    return <AuthPanel />;

  }


  // User is authenticated
  // Redirect away from login page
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


  // Display existing ordering application
  return (
    <>

      <header>
        <span>
          Welcome, {user.name}
        </span>

        <button onClick={logout}>
          Logout
        </button>
      </header>

      {error && (
        <p role="alert">{error}</p>
      )}

      <Storefront user={user} />

    </>
  );

}