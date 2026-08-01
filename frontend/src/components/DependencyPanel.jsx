import React, { useState, useEffect, useCallback } from "react";
import {
  X,
  Search,
  GitBranch,
  ArrowDownToLine,
  ArrowUpFromLine,
  AlertTriangle,
  CheckCircle2,
  Loader2,
  FileCode2,
} from "lucide-react";
import { dependencyApi } from "../api/client.js";

function FileList({ items, emptyLabel, direction }) {
  if (!items || items.length === 0) {
    return <p className="text-[12.5px] text-faint italic">{emptyLabel}</p>;
  }

  return (
    <div className="space-y-1.5">
      {items.map((item, i) => (
        <div
          key={i}
          className="flex items-start gap-2 bg-base border border-hairline rounded-lg px-3 py-2"
        >
          <FileCode2 size={13} className="text-faint mt-0.5 shrink-0" />
          <div className="min-w-0 flex-1">
            <div className="text-[12.5px] font-mono text-ink truncate">{item.file}</div>
            {item.imported_names && item.imported_names.length > 0 && (
              <div className="text-[11px] text-faint mt-0.5 truncate">
                {direction === "affected" ? "uses" : "imports"}:{" "}
                <span className="text-teal font-mono">{item.imported_names.join(", ")}</span>
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}

export default function DependencyPanel({ projectId, onClose }) {
  const [fileInput, setFileInput] = useState("");
  const [searchedFile, setSearchedFile] = useState(null);
  const [affected, setAffected] = useState(null);
  const [imports, setImports] = useState(null);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState("");

  const [circular, setCircular] = useState(null);
  const [checkingCircular, setCheckingCircular] = useState(true);

  useEffect(() => {
    dependencyApi
      .circular(projectId)
      .then(setCircular)
      .catch(() => setCircular(null))
      .finally(() => setCheckingCircular(false));
  }, [projectId]);

  const handleSearch = useCallback(
    async (e) => {
      e.preventDefault();
      const file = fileInput.trim();
      if (!file) return;

      setSearching(true);
      setError("");
      try {
        const [affectedRes, importsRes] = await Promise.all([
          dependencyApi.affected(projectId, file),
          dependencyApi.imports(projectId, file),
        ]);
        setAffected(affectedRes);
        setImports(importsRes);
        setSearchedFile(affectedRes.file || file);
      } catch (err) {
        setError(err?.response?.data?.detail || "Couldn't find that file in this project.");
        setAffected(null);
        setImports(null);
      } finally {
        setSearching(false);
      }
    },
    [fileInput, projectId]
  );

  return (
    <div className="fixed inset-0 z-30 flex justify-end bg-black/50 backdrop-blur-[2px]">
      <div className="w-full max-w-md bg-panel border-l border-hairline h-full flex flex-col animate-fadeUp">
        <div className="flex items-center justify-between px-5 py-4 border-b border-hairline shrink-0">
          <div className="flex items-center gap-2">
            <GitBranch size={16} className="text-amber" />
            <h2 className="font-display font-semibold text-[15px] text-ink">Dependency graph</h2>
          </div>
          <button
            onClick={onClose}
            className="text-faint hover:text-ink transition-colors p-1 rounded-md hover:bg-panelhover"
          >
            <X size={16} />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-5 py-4 space-y-5">
          {/* Circular dependency status */}
          <div
            className={`flex items-center gap-2.5 rounded-lg px-3.5 py-2.5 border ${
              checkingCircular
                ? "bg-base border-hairline"
                : circular?.has_circular_dependencies
                ? "bg-red-950/20 border-red-900/40"
                : "bg-teal-soft border-teal/30"
            }`}
          >
            {checkingCircular ? (
              <Loader2 size={15} className="animate-spin text-faint" />
            ) : circular?.has_circular_dependencies ? (
              <AlertTriangle size={15} className="text-red-400 shrink-0" />
            ) : (
              <CheckCircle2 size={15} className="text-teal shrink-0" />
            )}
            <span className="text-[12.5px] text-ink">
              {checkingCircular
                ? "Checking for circular dependencies…"
                : circular?.has_circular_dependencies
                ? `${circular.cycles.length} circular dependency chain(s) found`
                : "No circular dependencies detected"}
            </span>
          </div>

          {/* Search */}
          <form onSubmit={handleSearch}>
            <label className="block text-[12.5px] font-medium text-muted mb-1.5">
              Check a file
            </label>
            <div className="relative">
              <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint" />
              <input
                value={fileInput}
                onChange={(e) => setFileInput(e.target.value)}
                placeholder="e.g. state.py, app.py, graph.py"
                className="w-full bg-base border border-hairline rounded-lg pl-9 pr-3.5 py-2.5 text-[13.5px] font-mono text-ink placeholder:text-faint focus:border-amber focus:ring-1 focus:ring-amber/40 transition-colors outline-none"
              />
            </div>
            <button
              type="submit"
              disabled={searching || !fileInput.trim()}
              className="w-full mt-2.5 flex items-center justify-center gap-2 bg-amber hover:bg-amber-dim disabled:opacity-50 text-base font-semibold text-[13px] rounded-lg py-2 transition-colors"
            >
              {searching ? <Loader2 size={14} className="animate-spin" /> : "Check impact"}
            </button>
            {error && (
              <div className="text-[12.5px] text-red-400 bg-red-950/30 border border-red-900/40 rounded-lg px-3 py-2 mt-2.5">
                {error}
              </div>
            )}
          </form>

          {/* Results */}
          {searchedFile && (
            <div className="space-y-5 animate-fadeUp">
              <div>
                <div className="flex items-center gap-1.5 mb-2">
                  <ArrowDownToLine size={13} className="text-teal" />
                  <span className="text-[12px] font-medium text-ink">
                    Affected if{" "}
                    <span className="font-mono text-amber">{searchedFile.split(/[\\/]/).pop()}</span>{" "}
                    changes
                  </span>
                </div>
                <FileList
                  items={affected?.affected_files}
                  emptyLabel="Nothing in this project imports this file — it's isolated."
                  direction="affected"
                />
              </div>

              <div>
                <div className="flex items-center gap-1.5 mb-2">
                  <ArrowUpFromLine size={13} className="text-amber" />
                  <span className="text-[12px] font-medium text-ink">
                    What{" "}
                    <span className="font-mono text-amber">{searchedFile.split(/[\\/]/).pop()}</span>{" "}
                    imports
                  </span>
                </div>
                <FileList
                  items={imports?.imports}
                  emptyLabel="This file doesn't import anything else from the project."
                  direction="imports"
                />
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
