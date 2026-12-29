import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  ArrowDownToLine,
  ArrowRight,
  ArrowUpFromLine,
  CheckCircle2,
  FileCode2,
  GitBranch,
  Loader2,
  MoveRight,
  Search,
} from "lucide-react";
import { Drawer } from "../../components/ui/Drawer.jsx";
import { TextField } from "../../components/ui/TextField.jsx";
import Button from "../../components/ui/Button.jsx";
import { ErrorAlert, Skeleton } from "../../components/ui/Feedback.jsx";
import { dependencyApi } from "../../services/api/dependencies.api.js";
import { toUserMessage } from "../../services/api/errors.js";

function FileList({ items, emptyLabel, namesLabel }) {
  if (!items || items.length === 0) {
    return <p className="text-[12.5px] text-faint italic leading-relaxed">{emptyLabel}</p>;
  }
  return (
    <div className="space-y-1.5">
      {items.map((item, i) => (
        <div
          key={`${item.file}-${i}`}
          className="flex items-start gap-2 bg-surface-2/60 border border-border-subtle rounded-lg px-3 py-2"
        >
          <FileCode2 size={13} className="text-faint mt-0.5 shrink-0" aria-hidden="true" />
          <div className="min-w-0 flex-1">
            <div className="text-[12.5px] font-mono text-primary break-all">{item.file}</div>
            {item.imported_names?.length > 0 && (
              <div className="text-[11px] text-faint mt-0.5 break-all">
                {namesLabel}:{" "}
                <span className="text-secondary font-mono">{item.imported_names.join(", ")}</span>
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}

function CycleChain({ cycle }) {
  return (
    <div className="flex flex-wrap items-center gap-1 rounded-lg border border-danger/30 bg-danger-soft px-3 py-2">
      {cycle.map((part, i) => (
        <React.Fragment key={i}>
          {i > 0 && <MoveRight size={12} className="text-danger-text shrink-0" aria-hidden="true" />}
          <span className="font-mono text-[11.5px] text-danger-text break-all">{part}</span>
        </React.Fragment>
      ))}
    </div>
  );
}

/**
 * Dependency impact drawer. Data: /affected, /imports, /circular — the
 * circular response's actual `cycles` chains are rendered, not just counted.
 */
export default function DependencyPanel({ projectId, onClose }) {
  const [fileInput, setFileInput] = useState("");
  const [searchedFile, setSearchedFile] = useState(null);
  const [affected, setAffected] = useState(null);
  const [imports, setImports] = useState(null);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState("");

  const [circular, setCircular] = useState(null);
  const [checkingCircular, setCheckingCircular] = useState(true);
  const [circularError, setCircularError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    dependencyApi
      .circular(projectId, controller.signal)
      .then(setCircular)
      .catch((err) => {
        if (err?.name === "AbortError" || err?.code === "ERR_CANCELED") return;
        setCircularError(toUserMessage(err, "Couldn't check circular dependencies."));
      })
      .finally(() => {
        if (!controller.signal.aborted) setCheckingCircular(false);
      });
    return () => controller.abort();
  }, [projectId]);

  async function handleSearch(e) {
    e.preventDefault();
    const file = fileInput.trim();
    if (!file || searching) return;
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
      setError(toUserMessage(err, "Couldn't find that file in this project."));
      setAffected(null);
      setImports(null);
    } finally {
      setSearching(false);
    }
  }

  const baseName = searchedFile ? searchedFile.split(/[\\/]/).pop() : "";

  return (
    <Drawer open onClose={onClose} title="Dependency graph" icon={GitBranch} wide>
      <div className="space-y-6">
        {/* Circular dependency status */}
        {checkingCircular ? (
          <Skeleton className="h-[46px]" />
        ) : circularError ? (
          <div className="flex items-center gap-2.5 rounded-lg px-3.5 py-2.5 border bg-surface-2 border-border-subtle">
            <AlertTriangle size={15} className="text-warm shrink-0" />
            <span className="text-[12.5px] text-secondary-text">{circularError}</span>
          </div>
        ) : circular?.has_circular_dependencies ? (
          <div className="space-y-2">
            <div className="flex items-center gap-2.5 rounded-lg px-3.5 py-2.5 border bg-danger-soft border-danger/40">
              <AlertTriangle size={15} className="text-danger-text shrink-0" />
              <span className="text-[12.5px] text-primary">
                {circular.cycles.length} circular dependency chain{circular.cycles.length === 1 ? "" : "s"} found
              </span>
            </div>
            {circular.cycles.slice(0, 8).map((cycle, i) => (
              <CycleChain key={i} cycle={cycle} />
            ))}
            {circular.cycles.length > 8 && (
              <p className="text-[11.5px] text-faint">
                …and {circular.cycles.length - 8} more chains.
              </p>
            )}
          </div>
        ) : (
          <div className="flex items-center gap-2.5 rounded-lg px-3.5 py-2.5 border bg-success-soft border-success/30">
            <CheckCircle2 size={15} className="text-success-text shrink-0" />
            <span className="text-[12.5px] text-primary">No circular dependencies detected</span>
          </div>
        )}

        {/* File impact search */}
        <form onSubmit={handleSearch}>
          <TextField
            label="Check a file"
            name="dependency-file"
            value={fileInput}
            onChange={(e) => setFileInput(e.target.value)}
            placeholder="e.g. state.py, app.py, graph.py"
            className="[&_input]:font-mono [&_input]:text-[13.5px]"
            leadingIcon={
              <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint pointer-events-none" />
            }
          />
          <Button type="submit" disabled={searching || !fileInput.trim()} className="w-full mt-2.5">
            {searching ? <Loader2 size={14} className="animate-spin" /> : "Check impact"}
          </Button>
          <ErrorAlert message={error} className="mt-2.5" />
          <p className="text-[11.5px] text-faint mt-2.5 leading-relaxed">
            Affected files are those that import the selected file; imports are the project files it
            depends on. Partial names are resolved by the backend.
          </p>
        </form>

        {/* Results */}
        {searchedFile && (
          <div className="space-y-5 animate-fade-up">
            <div>
              <div className="flex items-center gap-1.5 mb-2">
                <ArrowDownToLine size={13} className="text-secondary" aria-hidden="true" />
                <span className="text-[12px] font-medium text-primary">
                  Affected if{" "}
                  <span className="font-mono text-accent-text">{baseName}</span> changes
                </span>
              </div>
              <FileList
                items={affected?.affected_files}
                emptyLabel="Nothing in this project imports this file — it's isolated."
                namesLabel="uses"
              />
            </div>

            <div>
              <div className="flex items-center gap-1.5 mb-2">
                <ArrowUpFromLine size={13} className="text-accent-text" aria-hidden="true" />
                <span className="text-[12px] font-medium text-primary">
                  What <span className="font-mono text-accent-text">{baseName}</span> imports
                </span>
              </div>
              <FileList
                items={imports?.imports}
                emptyLabel="This file doesn't import anything else from the project."
                namesLabel="imports"
              />
            </div>
          </div>
        )}

        {!searchedFile && !searching && (
          <p className="flex items-center gap-1.5 text-[12px] text-faint">
            Tip: exact file names and partial names both work
            <ArrowRight size={12} aria-hidden="true" />
            try <span className="font-mono">main.py</span>
          </p>
        )}
      </div>
    </Drawer>
  );
}
