import React from "react";
import NodeGraphAnimation from "../../components/shared/NodeGraphAnimation.jsx";
import { Logo, LogoMark } from "../../components/ui/Logo.jsx";
import { ThemeToggle } from "../../components/ui/ThemeToggle.jsx";

/**
 * Split auth layout: brand/pipeline panel on the left (lg+), form on the right.
 * `quote`/`subtext` carry the page-specific copy (login vs register).
 */
export default function AuthLayout({ quote, subtext, children }) {
  return (
    <div className="min-h-dvh w-full flex bg-app">
      <div className="hidden lg:flex flex-col justify-between w-[42%] border-r border-border-subtle bg-sidebar px-14 py-12 relative overflow-hidden">
        <Logo />
        <div className="flex-1 flex items-center justify-center py-10">
          <NodeGraphAnimation />
        </div>
        <div className="max-w-xs">
          <p className="text-[15px] text-primary leading-snug font-medium">{quote}</p>
          <p className="text-[13px] text-secondary-text mt-1.5 leading-relaxed">{subtext}</p>
        </div>
      </div>

      <div className="flex-1 flex flex-col min-w-0">
        <div className="flex w-full max-w-full items-center justify-between gap-3 px-4 py-4 sm:px-6 lg:px-8">
          {/* Compact mark on phones so the theme selector always fits beside it. */}
          <div className="min-w-0 lg:hidden">
            <span className="sm:hidden">
              <LogoMark />
            </span>
            <span className="hidden sm:block">
              <Logo />
            </span>
          </div>
          <div className="hidden lg:block" />
          <ThemeToggle className="w-fit shrink-0" />
        </div>
        <div className="flex-1 flex items-center justify-center px-6 pb-10">
          <div className="w-full max-w-[380px] animate-fade-up">{children}</div>
        </div>
      </div>
    </div>
  );
}
