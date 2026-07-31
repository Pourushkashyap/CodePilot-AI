import React from "react";
import { FolderGit2 } from "lucide-react";

const TYPE_COLOR = {
  Python: "bg-amber",
  "Node.js": "bg-teal",
};

function typeChipColor(projectType) {
  if (projectType.includes("Python") && projectType.includes("Node")) return "bg-amber";
  if (projectType.includes("Python")) return "bg-amber";
  if (projectType.includes("Node")) return "bg-teal";
  return "bg-faint";
}

export default function ProjectRow({ project, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`w-full text-left px-3 py-2.5 rounded-lg flex items-start gap-2.5 transition-colors group ${
        active ? "bg-panelhover" : "hover:bg-panel"
      }`}
    >
      <FolderGit2
        size={16}
        className={`mt-0.5 shrink-0 ${active ? "text-amber" : "text-faint group-hover:text-muted"}`}
      />
      <div className="min-w-0 flex-1">
        <div
          className={`text-[13px] font-medium truncate ${
            active ? "text-ink" : "text-muted group-hover:text-ink"
          }`}
        >
          {project.project_name}
        </div>
        <div className="flex items-center gap-1.5 mt-1">
          <span className={`w-1.5 h-1.5 rounded-full ${typeChipColor(project.project_type)}`} />
          <span className="text-[11px] text-faint truncate font-mono">{project.project_type}</span>
        </div>
      </div>
    </button>
  );
}
