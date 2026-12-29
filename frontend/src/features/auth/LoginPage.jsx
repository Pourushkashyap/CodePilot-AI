import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowRight, Loader2 } from "lucide-react";
import AuthLayout from "../../app/layouts/AuthLayout.jsx";
import { useAuth } from "../../app/providers/useAuth.js";
import { TextField } from "../../components/ui/TextField.jsx";
import Button from "../../components/ui/Button.jsx";
import { ErrorAlert } from "../../components/ui/Feedback.jsx";
import PasswordField from "./PasswordField.jsx";
import { toUserMessage } from "../../services/api/errors.js";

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
      navigate("/", { replace: true });
    } catch (err) {
      setError(toUserMessage(err, "Couldn't sign in. Check your details."));
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthLayout
      quote="Every question runs through a real pipeline — not a guess."
      subtext="Repository, parser, embedding, retriever, and answer agents — chained together so answers stay grounded in your actual code."
    >
      <h1 className="text-[26px] font-semibold text-primary tracking-tight">Welcome back</h1>
      <p className="text-secondary-text text-[14px] mt-1.5 mb-8">
        Sign in to keep exploring your repositories.
      </p>

      <form onSubmit={handleSubmit} className="space-y-4" noValidate={false}>
        <TextField
          label="Email"
          name="email"
          type="email"
          required
          autoComplete="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="you@example.com"
        />
        <PasswordField
          name="password"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="••••••••"
        />
        <ErrorAlert message={error} />
        <Button type="submit" disabled={loading} className="w-full">
          {loading ? (
            <Loader2 size={16} className="animate-spin" />
          ) : (
            <>
              Sign in <ArrowRight size={15} />
            </>
          )}
        </Button>
      </form>

      <p className="text-[13.5px] text-secondary-text mt-7 text-center">
        New to CodePilot?{" "}
        <Link to="/register" className="text-accent-text hover:text-accent font-medium">
          Create an account
        </Link>
      </p>
    </AuthLayout>
  );
}
