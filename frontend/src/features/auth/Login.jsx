
import { useState } from "react";
import { Navigate } from "react-router-dom";
import useAuth from "../../hooks/useAuth";

export default function Login() {
  const { login, loading, isAuthenticated } = useAuth();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");

    try {
      await login(username, password);
    } catch {
      setError("Invalid username or password. Please try again.");
    }
  };

  return (
    <div className="min-h-screen bg-[#f7f7f5] flex items-center justify-center px-4">
      <div className="w-full max-w-md bg-white border border-gray-200 p-9">
        <div className="mb-9">
          <h1 className="text-2xl font-semibold text-[#20252d]">
            UrbanOS
          </h1>
          <p className="text-sm text-gray-500 mt-2">
            Business management, simplified.
          </p>
        </div>

        <h2 className="text-xl font-semibold text-[#20252d]">
          Welcome back
        </h2>
        <p className="text-sm text-gray-500 mt-1 mb-7">
          Sign in to your workspace.
        </p>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="block text-sm font-medium mb-2">
              Username
            </label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoComplete="username"
              required
              className="w-full border border-gray-300 px-3 py-2.5 outline-none focus:border-[#263b59]"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">
              Password
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              required
              className="w-full border border-gray-300 px-3 py-2.5 outline-none focus:border-[#263b59]"
            />
          </div>

          {error && (
            <p className="text-sm text-red-600">{error}</p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-[#263b59] text-white py-3 hover:bg-[#1d2d44] disabled:opacity-50"
          >
            {loading ? "Signing in..." : "Sign in"}
          </button>
        </form>

        <p className="text-xs text-gray-400 mt-8 text-center">
          UrbanOS · Business Management Platform
        </p>
      </div>
    </div>
  );
}
