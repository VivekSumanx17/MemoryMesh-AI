
import { useState } from "react";
import {
  BrainCircuit,
  LockKeyhole,
  Play
} from "lucide-react";

import api, {
  setAccessPassword,
  clearAccessPassword,
  setDemoMode,
  isDemoAvailable
} from "../api/client";

import "./Login.css";

export default function Login({ onLogin }) {

  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleLogin(event) {
    event.preventDefault();

    if (!password || loading) return;

    setLoading(true);
    setError("");

    try {
      setAccessPassword(password);

      await api.get("/system");

      onLogin();

    } catch (err) {
      clearAccessPassword();

      setError(
        err.response?.status === 401
          ? "Incorrect access password."
          : "Unable to connect to the backend."
      );

    } finally {
      setLoading(false);
    }
  }

  async function handleDemo() {

    if (loading) return;

    setLoading(true);
    setError("");

    try {
      setDemoMode();

      await api.get("/system");

      onLogin();

    } catch {
      clearAccessPassword();
      setError("Demo backend unavailable. Please try again.");

    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mm-login-page">
      <div className="mm-login-card">

        <div className="mm-login-logo">
          <BrainCircuit size={42} />
        </div>

        <h1>MemoryMesh AI</h1>

        <p className="mm-login-subtitle">
          Conflict-Aware Long-Term AI Memory Engine
        </p>

        <form onSubmit={handleLogin}>

          <label htmlFor="access-password">
            Access Password
          </label>

          <div className="mm-login-input">
            <LockKeyhole size={18} />

            <input
              id="access-password"
              type="password"
              placeholder="Enter access password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading || !password}
          >
            {loading
              ? "Connecting..."
              : "Access Dashboard"}
          </button>

        </form>

        {isDemoAvailable && (
          <>
            <div className="mm-demo-divider">
              OR
            </div>

            <button
              type="button"
              className="mm-demo-button"
              onClick={handleDemo}
              disabled={loading}
            >
              <Play size={18} />
              Try Live Demo
            </button>

            <p className="mm-demo-description">
              No password required. Explore MemoryMesh AI
              with a separate public demo workspace.
            </p>
          </>
        )}

        {error && (
          <p className="mm-login-error" role="alert">
            {error}
          </p>
        )}

        <div className="mm-login-footer">
          Secure Knowledge Management
        </div>

      </div>
    </div>
  );
}
