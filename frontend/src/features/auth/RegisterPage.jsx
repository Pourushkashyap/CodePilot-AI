import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowRight, Check, Loader2 } from "lucide-react";
import AuthLayout from "../../app/layouts/AuthLayout.jsx";
import { useAuth } from "../../app/providers/useAuth.js";
import { TextField } from "../../components/ui/TextField.jsx";
import Button from "../../components/ui/Button.jsx";
import { ErrorAlert } from "../../components/ui/Feedback.jsx";
import PasswordField from "./PasswordField.jsx";
import { toUserMessage } from "../../services/api/errors.js";
import { cn } from "../../lib/cn.js";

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
      navigate("/", { replace: true });
    } catch (err) {
      setError(toUserMessage(err, "Couldn't create your account."));
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthLayout
      quote="Point it at a repo. Ask it anything."
      subtext="A local path or a public GitHub URL is all it needs to start mapping your codebase."
    >
      <h1 className="text-[26px] font-semibold text-primary tracking-tight">Create your account</h1>
      <p className="text-secondary-text text-[14px] mt-1.5 mb-8">
        Free to start. No credit card needed.
      </p>

      <form onSubmit={handleSubmit} className="space-y-4">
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
          autoComplete="new-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="At least 8 characters"
          hint={
            password.length > 0 ? (
              <div
                className={cn(
                  "flex items-center gap-1.5 mt-1.5 text-[12px]",
                  passwordOk ? "text-success-text" : "text-faint"
                )}
              >
                <Check size={13} /> At least 8 characters
              </div>
            ) : null
          }
        />
        <ErrorAlert message={error} />
        <Button type="submit" disabled={loading} className="w-full">
          {loading ? (
            <Loader2 size={16} className="animate-spin" />
          ) : (
            <>
              Create account <ArrowRight size={15} />
            </>
          )}
        </Button>
      </form>

      <p className="text-[13.5px] text-secondary-text mt-7 text-center">
        Already have an account?{" "}
        <Link to="/login" className="text-accent-text hover:text-accent font-medium">
          Sign in
        </Link>
      </p>
    </AuthLayout>
  );
}
