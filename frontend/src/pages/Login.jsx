import { useState } from "react";
import { BrainCircuit, LockKeyhole } from "lucide-react";
import api, {
  setAccessPassword,
  clearAccessPassword,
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

          {error && (
            <p className="mm-login-error" role="alert">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading || !password}
          >
            {loading
              ? "Verifying access..."
              : "Access Dashboard"}
          </button>
        </form>

        <div className="mm-login-footer">
          Secure Knowledge Management
        </div>
      </div>
    </div>
  );
}