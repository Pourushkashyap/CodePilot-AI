import React from "react";
import { LogOut, Moon } from "lucide-react";
import { useAuth } from "../../app/providers/useAuth.js";
import { useTheme } from "../../app/providers/useTheme.js";
import Button from "../../components/ui/Button.jsx";
import { ThemeToggle } from "../../components/ui/ThemeToggle.jsx";

function Section({ title, description, children }) {
  return (
    <section className="rounded-xl border border-border-subtle bg-surface-1 px-5 py-5">
      <h2 className="text-[15px] font-semibold text-primary">{title}</h2>
      {description && <p className="text-[12.5px] text-faint mt-1 leading-relaxed">{description}</p>}
      <div className="mt-4">{children}</div>
    </section>
  );
}

export default function SettingsPage() {
  const { user, logout } = useAuth();
  const { mode } = useTheme();

  return (
    <div className="flex-1 overflow-y-auto min-h-0">
      <div className="max-w-3xl mx-auto px-5 sm:px-8 py-8 sm:py-10 space-y-4">
        <div>
          <h1 className="text-[26px] font-semibold text-primary tracking-tight">Settings</h1>
          <p className="text-secondary-text text-[14px] mt-1">Account and appearance preferences.</p>
        </div>

        <Section
          title="Appearance"
          description={`Theme mode: ${mode}. Your choice is stored on this device and applies everywhere.`}
        >
          <ThemeToggle className="max-w-xs" />
          <div className="flex items-center gap-2 mt-4 text-[12px] text-faint">
            <Moon size={13} />
            <span>
              Dark is the default · Light mode is equally polished in the Kyoto Mist palette.
            </span>
          </div>
        </Section>

        <Section title="Account" description="Signed-in identity for this workspace.">
          <dl className="space-y-3 text-[13.5px]">
            <div className="flex items-center justify-between gap-4">
              <dt className="text-secondary-text">Email</dt>
              <dd className="text-primary font-medium truncate">{user?.email || "—"}</dd>
            </div>
            <div className="flex items-center justify-between gap-4">
              <dt className="text-secondary-text">User ID</dt>
              <dd className="font-mono text-[12.5px] text-primary truncate">{user?.userId || "—"}</dd>
            </div>
          </dl>
          <p className="text-[12px] text-faint mt-4 leading-relaxed">
            Email and password changes are not available yet — the backend exposes no account
            endpoint for them. Authentication itself (JWT, 7-day sessions) is unchanged.
          </p>
        </Section>

        <Section title="Session">
          <Button variant="secondary" onClick={logout}>
            <LogOut size={15} /> Sign out
          </Button>
        </Section>
      </div>
    </div>
  );
}
