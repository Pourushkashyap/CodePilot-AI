import React, { useEffect, useRef, useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  ChevronDown,
  FolderGit2,
  LayoutGrid,
  LogOut,
  Menu,
  MessagesSquare,
  Settings,
  X,
} from "lucide-react";
import { useAuth } from "../providers/useAuth.js";
import { Logo } from "../../components/ui/Logo.jsx";
import { ThemeToggle } from "../../components/ui/ThemeToggle.jsx";
import { lastProjectStorage } from "../../lib/tokenStorage.js";
import { cn } from "../../lib/cn.js";

function NavItem({ to, icon: Icon, children, active }) {
  return (
    <NavLink
      to={to}
      className={cn(
        "flex items-center gap-2.5 rounded-lg px-3 py-2 text-[13.5px] font-medium transition-colors",
        active
          ? "bg-surface-hover text-primary"
          : "text-secondary-text hover:text-primary hover:bg-surface-hover"
      )}
    >
      <Icon size={16} className={active ? "text-accent-text" : "text-faint"} />
      {children}
    </NavLink>
  );
}

function UserMenu() {
  const { user, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    function onClick(e) {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    }
    function onKey(e) {
      if (e.key === "Escape") setOpen(false);
    }
    document.addEventListener("mousedown", onClick);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onClick);
      document.removeEventListener("keydown", onKey);
    };
  }, []);

  if (!user) return null;

  const initials = user.email.slice(0, 2).toUpperCase();
  const name = user.email.split("@")[0];

  return (
    <div className="relative" ref={ref}>
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-haspopup="menu"
        aria-expanded={open}
        className="flex items-center gap-2.5 w-full px-2 py-1.5 rounded-lg hover:bg-surface-hover transition-colors group"
      >
        <div className="w-8 h-8 rounded-full bg-secondary-soft border border-secondary/40 flex items-center justify-center text-secondary font-semibold text-[12px] shrink-0">
          {initials}
        </div>
        <div className="flex-1 text-left min-w-0">
          <div className="text-[13px] font-medium text-primary truncate capitalize">{name}</div>
          <div className="text-[11px] text-faint truncate">{user.email}</div>
        </div>
        <ChevronDown size={14} className="text-faint group-hover:text-secondary-text shrink-0" />
      </button>

      {open && (
        <div
          role="menu"
          className="absolute bottom-full left-0 mb-1.5 w-full bg-surface-overlay border border-border-subtle rounded-lg shadow-panel overflow-hidden animate-fade-up z-20 py-1"
        >
          <button
            type="button"
            role="menuitem"
            onClick={() => {
              setOpen(false);
              navigate("/settings");
            }}
            className="w-full flex items-center gap-2.5 px-3 py-2 text-[13px] text-secondary-text hover:text-primary hover:bg-surface-hover transition-colors"
          >
            <Settings size={14} /> Settings
          </button>
          <button
            type="button"
            role="menuitem"
            onClick={logout}
            className="w-full flex items-center gap-2.5 px-3 py-2 text-[13px] text-secondary-text hover:text-primary hover:bg-surface-hover transition-colors"
          >
            <LogOut size={14} /> Sign out
          </button>
        </div>
      )}
    </div>
  );
}

export default function AppShell() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const lastProjectId = lastProjectStorage.get();
  const workspaceTarget = lastProjectId ? `/workspace/${lastProjectId}` : "/repositories";
  const inWorkspace = location.pathname.startsWith("/workspace/");

  useEffect(() => {
    setMobileOpen(false);
  }, [location.pathname]);

  return (
    <div className="flex h-dvh bg-app text-primary overflow-hidden">
      {mobileOpen && (
        <button
          type="button"
          aria-label="Close navigation"
          onClick={() => setMobileOpen(false)}
          className="fixed inset-0 z-40 bg-[var(--overlay)] lg:hidden cursor-default"
        />
      )}

      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-50 w-[272px] shrink-0 bg-sidebar border-r border-border-subtle",
          "flex flex-col h-dvh transition-transform duration-200 ease-out",
          mobileOpen ? "translate-x-0" : "-translate-x-full",
          "lg:static lg:z-auto lg:translate-x-0"
        )}
        aria-label="Primary navigation"
      >
        <div className="px-4 pt-5 pb-4 flex items-center gap-2">
          <Link to="/" className="flex-1 min-w-0" aria-label="CodePilot home">
            <Logo />
          </Link>
          <button
            type="button"
            onClick={() => setMobileOpen(false)}
            aria-label="Close navigation"
            className="lg:hidden w-8 h-8 flex items-center justify-center rounded-lg text-faint hover:text-primary hover:bg-surface-hover transition-colors"
          >
            <X size={17} />
          </button>
        </div>

        <nav className="px-3 space-y-1">
          <NavItem to="/" icon={LayoutGrid} active={location.pathname === "/"}>
            Overview
          </NavItem>
          <NavItem
            to="/repositories"
            icon={FolderGit2}
            active={location.pathname.startsWith("/repositories")}
          >
            Repositories
          </NavItem>
          <NavItem to={workspaceTarget} icon={MessagesSquare} active={inWorkspace}>
            AI Workspace
          </NavItem>
          <NavItem to="/settings" icon={Settings} active={location.pathname === "/settings"}>
            Settings
          </NavItem>
        </nav>

        <div className="flex-1" />

        <div className="p-3 space-y-3 border-t border-border-subtle">
          <ThemeToggle />
          <UserMenu />
        </div>
      </aside>

      <div className="flex-1 flex flex-col min-w-0">
        <div className="lg:hidden shrink-0 h-14 px-3 flex items-center gap-2 border-b border-border-subtle bg-sidebar">
          <button
            type="button"
            onClick={() => setMobileOpen(true)}
            aria-label="Open navigation"
            className="w-9 h-9 flex items-center justify-center rounded-lg bg-surface-1 border border-border-subtle text-secondary-text hover:text-primary transition-colors"
          >
            <Menu size={18} />
          </button>
          <Logo />
        </div>
        <main className="flex-1 min-h-0 min-w-0 flex flex-col">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
