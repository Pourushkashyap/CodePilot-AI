import React, { useState, useRef, useEffect } from "react";
import { LogOut, ChevronDown } from "lucide-react";
import { useAuth } from "../context/AuthContext.jsx";

export default function UserMenu() {
  const { user, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    function onClick(e) {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    }
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  if (!user) return null;

  const initials = user.email.slice(0, 2).toUpperCase();
  const name = user.email.split("@")[0];

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((o) => !o)}
        className="flex items-center gap-2.5 w-full px-2.5 py-2 rounded-lg hover:bg-panelhover transition-colors group"
      >
        <div className="w-8 h-8 rounded-full bg-teal-soft border border-teal/40 flex items-center justify-center text-teal font-display font-semibold text-[12px] shrink-0">
          {initials}
        </div>
        <div className="flex-1 text-left min-w-0">
          <div className="text-[13px] font-medium text-ink truncate capitalize">{name}</div>
          <div className="text-[11px] text-faint truncate">{user.email}</div>
        </div>
        <ChevronDown size={14} className="text-faint group-hover:text-muted shrink-0" />
      </button>

      {open && (
        <div className="absolute bottom-full left-0 mb-1.5 w-full bg-panel border border-hairline rounded-lg shadow-panel overflow-hidden animate-fadeUp z-20">
          <button
            onClick={logout}
            className="w-full flex items-center gap-2.5 px-3 py-2.5 text-[13px] text-muted hover:text-ink hover:bg-panelhover transition-colors"
          >
            <LogOut size={14} />
            Sign out
          </button>
        </div>
      )}
    </div>
  );
}
