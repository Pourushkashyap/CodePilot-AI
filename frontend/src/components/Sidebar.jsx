import React from "react";
import { Plus, Search } from "lucide-react";
import ProjectRow from "./ProjectRow.jsx";
import UserMenu from "./UserMenu.jsx";

export default function Sidebar({ projects, activeId, onSelect, onNew, search, onSearchChange }) {
  return (
    <aside className="w-[280px] shrink-0 bg-base border-r border-hairline flex flex-col h-screen">
      <div className="px-4 pt-5 pb-3 flex items-center gap-2.5">
        <div className="w-7 h-7 rounded-md bg-amber flex items-center justify-center font-display font-bold text-base text-[13px]">
          C
        </div>
        <span className="font-display font-semibold text-[15px] tracking-tight">CodePilot AI</span>
      </div>

      <div className="px-3 pb-3">
        <button
          onClick={onNew}
          className="w-full flex items-center justify-center gap-2 bg-amber hover:bg-amber-dim text-base font-semibold text-[13.5px] rounded-lg py-2.5 transition-colors shadow-glow"
        >
          <Plus size={15} />
          New project
        </button>
      </div>

      <div className="px-3 pb-2">
        <div className="relative">
          <Search size={13} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-faint" />
          <input
            value={search}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Search projects"
            className="w-full bg-panel border border-hairline rounded-md pl-7 pr-2.5 py-1.5 text-[12.5px] text-ink placeholder:text-faint focus:border-amber/60 outline-none transition-colors"
          />
        </div>
      </div>

      <div className="flex-1 overflow-y-auto px-2 py-1.5 space-y-1">
        {projects.length === 0 ? (
          <div className="px-3 py-8 text-center">
            <p className="text-[12.5px] text-faint leading-relaxed">
              No repositories yet.
              <br />
              Add one to start asking questions.
            </p>
          </div>
        ) : (
          projects.map((p) => (
            <ProjectRow
              key={p.project_id}
              project={p}
              active={p.project_id === activeId}
              onClick={() => onSelect(p.project_id)}
            />
          ))
        )}
      </div>

      <div className="p-2.5 border-t border-hairline">
        <UserMenu />
      </div>
    </aside>
  );
}
