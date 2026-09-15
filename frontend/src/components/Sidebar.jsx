import React from "react";
import { Plus, Search, X } from "lucide-react";
import ProjectRow from "./ProjectRow.jsx";
import UserMenu from "./UserMenu.jsx";

export default function Sidebar({
  projects,
  activeId,
  onSelect,
  onNew,
  search,
  onSearchChange,
  mobileOpen,
  onClose,
}) {
  return (
    <>
      {/* Mobile backdrop */}
      {mobileOpen && (
        <button
          type="button"
          aria-label="Close sidebar"
          onClick={onClose}
          className="fixed inset-0 z-40 bg-black/55 backdrop-blur-[1px] md:hidden"
        />
      )}

      {/* Sidebar */}
      <aside
        className={`
          fixed inset-y-0 left-0 z-50
          w-[280px] shrink-0
          bg-base border-r border-hairline
          flex flex-col h-screen
          transition-transform duration-200 ease-out
          ${mobileOpen ? "translate-x-0" : "-translate-x-full"}
          md:static md:z-auto md:translate-x-0
        `}
      >
        {/* HEADER */}
        <div className="px-4 pt-5 pb-3 flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-md bg-amber flex items-center justify-center font-display font-bold text-base text-[13px]">
            C
          </div>

          <span className="font-display font-semibold text-[15px] tracking-tight flex-1">
            CodePilot AI
          </span>

          {/* Close button - mobile only */}
          <button
            onClick={onClose}
            aria-label="Close sidebar"
            className="md:hidden w-8 h-8 flex items-center justify-center rounded-lg text-faint hover:text-ink hover:bg-panelhover transition-colors"
          >
            <X size={17} />
          </button>
        </div>

        {/* NEW PROJECT */}
        <div className="px-3 pb-3">
          <button
            onClick={onNew}
            className="w-full flex items-center justify-center gap-2 bg-amber hover:bg-amber-dim text-base font-semibold text-[13.5px] rounded-lg py-2.5 transition-colors shadow-glow"
          >
            <Plus size={15} />
            New project
          </button>
        </div>

        {/* SEARCH */}
        <div className="px-3 pb-2">
          <div className="relative">
            <Search
              size={13}
              className="absolute left-2.5 top-1/2 -translate-y-1/2 text-faint"
            />

            <input
              value={search}
              onChange={(e) => onSearchChange(e.target.value)}
              placeholder="Search projects"
              className="w-full bg-panel border border-hairline rounded-md pl-7 pr-2.5 py-1.5 text-[12.5px] text-ink placeholder:text-faint focus:border-amber/60 outline-none transition-colors"
            />
          </div>
        </div>

        {/* PROJECT LIST */}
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

        {/* USER MENU */}
        <div className="p-2.5 border-t border-hairline">
          <UserMenu />
        </div>
      </aside>
    </>
  );
}