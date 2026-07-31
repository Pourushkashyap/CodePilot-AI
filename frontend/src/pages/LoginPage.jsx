import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowRight, Loader2 } from "lucide-react";
import { useAuth } from "../context/AuthContext.jsx";
import NodeGraphAnimation from "../components/NodeGraphAnimation.jsx";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      navigate("/");
    } catch (err) {
      setError(err?.response?.data?.detail || "Couldn't sign in. Check your details.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen w-full flex bg-base">
      {/* Left: signature node-graph panel */}
      <div className="hidden lg:flex flex-col justify-between w-[42%] border-r border-hairline px-14 py-12 relative overflow-hidden">
        <div>
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-amber flex items-center justify-center font-display font-bold text-base text-[15px]">
              C
            </div>
            <span className="font-display font-semibold text-lg tracking-tight">CodePilot AI</span>
          </div>
        </div>

        <div className="flex-1 flex items-center justify-center">
          <NodeGraphAnimation />
        </div>

        <div className="max-w-xs">
          <p className="font-display text-[15px] text-ink leading-snug">
            Every question runs through a real pipeline &mdash; not a guess.
          </p>
          <p className="text-[13px] text-muted mt-1.5 leading-relaxed">
            Repository, parser, embedding, retriever, and answer agents — chained
            together so answers stay grounded in your actual code.
          </p>
        </div>
      </div>

      {/* Right: form */}
      <div className="flex-1 flex items-center justify-center px-6">
        <div className="w-full max-w-[380px] animate-fadeUp">
          <div className="lg:hidden flex items-center gap-2.5 mb-10 justify-center">
            <div className="w-8 h-8 rounded-lg bg-amber flex items-center justify-center font-display font-bold text-base text-[15px]">
              C
            </div>
            <span className="font-display font-semibold text-lg">CodePilot AI</span>
          </div>

          <h1 className="font-display text-[26px] font-semibold text-ink">Welcome back</h1>
          <p className="text-muted text-[14px] mt-1.5 mb-8">
            Sign in to keep exploring your repositories.
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-[12.5px] font-medium text-muted mb-1.5">
                Email
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full bg-panel border border-hairline rounded-lg px-3.5 py-2.5 text-[14px] text-ink placeholder:text-faint focus:border-amber focus:ring-1 focus:ring-amber/40 transition-colors outline-none"
              />
            </div>

            <div>
              <label className="block text-[12.5px] font-medium text-muted mb-1.5">
                Password
              </label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full bg-panel border border-hairline rounded-lg px-3.5 py-2.5 text-[14px] text-ink placeholder:text-faint focus:border-amber focus:ring-1 focus:ring-amber/40 transition-colors outline-none"
              />
            </div>

            {error && (
              <div className="text-[13px] text-red-400 bg-red-950/30 border border-red-900/40 rounded-lg px-3 py-2">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center gap-2 bg-amber hover:bg-amber-dim disabled:opacity-60 text-base font-semibold text-[14px] rounded-lg py-2.5 transition-colors shadow-glow"
            >
              {loading ? (
                <Loader2 size={16} className="animate-spin" />
              ) : (
                <>
                  Sign in <ArrowRight size={15} />
                </>
              )}
            </button>
          </form>

          <p className="text-[13.5px] text-muted mt-7 text-center">
            New to CodePilot?{" "}
            <Link to="/register" className="text-amber hover:text-amber-dim font-medium">
              Create an account
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
