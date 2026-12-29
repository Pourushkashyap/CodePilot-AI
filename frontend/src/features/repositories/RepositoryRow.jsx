import React from "react";
import { Link } from "react-router-dom";
import { FolderGit2, MessagesSquare } from "lucide-react";
import { Badge, TypeDot } from "../../components/ui/Badge.jsx";
import { formatDate } from "./useProjects.js";
import { cn } from "../../lib/cn.js";

export default function RepositoryRow({ project, active = false }) {
  return (
    <div
      className={cn(
        "group flex items-center gap-3.5 rounded-xl border px-4 py-3.5 transition-colors",
        active
          ? "bg-surface-hover border-border-strong"
          : "bg-surface-1 border-border-subtle hover:bg-surface-hover hover:border-border-strong"
      )}
    >
      <FolderGit2
        size={18}
        className={cn("shrink-0", active ? "text-accent-text" : "text-faint group-hover:text-secondary-text")}
      />
      <div className="min-w-0 flex-1">
        <Link
          to={`/repositories/${project.project_id}`}
          className="block text-[14px] font-medium text-primary truncate hover:text-accent-text transition-colors"
        >
          {project.project_name}
        </Link>
        <div className="flex items-center gap-2 mt-1 min-w-0">
          <TypeDot projectType={project.project_type} />
          <span className="text-[11.5px] text-faint truncate font-mono">{project.project_type}</span>
          {project.source && (
            <span className="text-[11.5px] text-faint truncate font-mono hidden md:inline">
              {project.source}
            </span>
          )}
        </div>
      </div>
      <Badge tone="success" className="hidden sm:inline-flex shrink-0">
        Indexed
      </Badge>
      <span className="text-[11.5px] text-faint shrink-0 hidden lg:inline">
        {formatDate(project.created_at)}
      </span>
      <Link
        to={`/workspace/${project.project_id}`}
        aria-label={`Open AI workspace for ${project.project_name}`}
        title="Open AI workspace"
        className="shrink-0 w-9 h-9 flex items-center justify-center rounded-lg border border-border-subtle bg-surface-1 text-secondary-text hover:text-accent-text hover:border-accent/50 transition-colors"
      >
        <MessagesSquare size={16} />
      </Link>
    </div>
  );
}
