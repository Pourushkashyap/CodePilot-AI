import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowRight, Loader2, Check } from "lucide-react";
import { useAuth } from "../context/AuthContext.jsx";
import NodeGraphAnimation from "../components/NodeGraphAnimation.jsx";

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const passwordOk = password.length >= 8;

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    if (!passwordOk) {
      setError("Password must be at least 8 characters.");
      return;
    }
    setLoading(true);
    try {
      await register(email, password);
      navigate("/");
    } catch (err) {
      setError(err?.response?.data?.detail || "Couldn't create your account.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen w-full flex bg-base">
      <div className="hidden lg:flex flex-col justify-between w-[42%] border-r border-hairline px-14 py-12">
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
            Point it at a repo. Ask it anything.
          </p>
          <p className="text-[13px] text-muted mt-1.5 leading-relaxed">
            A local path or a public GitHub URL is all it needs to start mapping
            your codebase.
          </p>
        </div>
      </div>

      <div className="flex-1 flex items-center justify-center px-6">
        <div className="w-full max-w-[380px] animate-fadeUp">
          <div className="lg:hidden flex items-center gap-2.5 mb-10 justify-center">
            <div className="w-8 h-8 rounded-lg bg-amber flex items-center justify-center font-display font-bold text-base text-[15px]">
              C
            </div>
            <span className="font-display font-semibold text-lg">CodePilot AI</span>
          </div>

          <h1 className="font-display text-[26px] font-semibold text-ink">Create your account</h1>
          <p className="text-muted text-[14px] mt-1.5 mb-8">
            Free to start. No credit card needed.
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
                placeholder="At least 8 characters"
                className="w-full bg-panel border border-hairline rounded-lg px-3.5 py-2.5 text-[14px] text-ink placeholder:text-faint focus:border-amber focus:ring-1 focus:ring-amber/40 transition-colors outline-none"
              />
              {password.length > 0 && (
                <div
                  className={`flex items-center gap-1.5 mt-1.5 text-[12px] ${
                    passwordOk ? "text-teal" : "text-faint"
                  }`}
                >
                  <Check size={13} />
                  At least 8 characters
                </div>
              )}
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
                  Create account <ArrowRight size={15} />
                </>
              )}
            </button>
          </form>

          <p className="text-[13.5px] text-muted mt-7 text-center">
            Already have an account?{" "}
            <Link to="/login" className="text-amber hover:text-amber-dim font-medium">
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
