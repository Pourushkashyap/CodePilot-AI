import React, { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { FolderGit2, Plus, RefreshCw, Search } from "lucide-react";
import Button from "../../components/ui/Button.jsx";
import { TextField } from "../../components/ui/TextField.jsx";
import { ErrorAlert, EmptyState, Skeleton } from "../../components/ui/Feedback.jsx";
import RepositoryRow from "./RepositoryRow.jsx";
import NewRepositoryModal from "./NewRepositoryModal.jsx";
import { useProjects } from "./useProjects.js";
import { lastProjectStorage } from "../../lib/tokenStorage.js";

export default function RepositoriesPage() {
  const { projects, loading, error, reload } = useProjects();
  const [search, setSearch] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const navigate = useNavigate();

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return projects;
    return projects.filter(
      (p) =>
        p.project_name?.toLowerCase().includes(q) ||
        p.source?.toLowerCase().includes(q) ||
        p.project_type?.toLowerCase().includes(q)
    );
  }, [projects, search]);

  function handleIngested(result) {
    setModalOpen(false);
    reload();
    if (result?.project_id) {
      lastProjectStorage.set(result.project_id);
      navigate(`/workspace/${result.project_id}`);
    }
  }

  return (
    <div className="flex-1 overflow-y-auto min-h-0">
      <div className="max-w-5xl mx-auto px-5 sm:px-8 py-8 sm:py-10">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-[26px] font-semibold text-primary tracking-tight">Repositories</h1>
            <p className="text-secondary-text text-[14px] mt-1">
              Connected codebases. Indexing runs once — questions stay grounded in these files.
            </p>
          </div>
          <Button onClick={() => setModalOpen(true)} className="shrink-0">
            <Plus size={15} /> Add repository
          </Button>
        </div>

        <div className="mt-7 max-w-md">
          <TextField
            name="repo-search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by name, source, or type…"
            aria-label="Search repositories"
            leadingIcon={
              <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint pointer-events-none" />
            }
          />
        </div>

        <div className="mt-6">
          <ErrorAlert message={error} className="mb-4" />
          {error && (
            <Button variant="ghost" size="sm" onClick={reload} className="mb-2">
              <RefreshCw size={13} /> Retry
            </Button>
          )}

          {loading ? (
            <div className="space-y-2.5" aria-label="Loading repositories">
              {[0, 1, 2, 3].map((i) => (
                <Skeleton key={i} className="h-[64px]" />
              ))}
            </div>
          ) : projects.length === 0 && !error ? (
            <EmptyState
              icon={FolderGit2}
              title="No repositories yet"
              description="Add a local path or a public GitHub URL to start asking questions about your code."
              action={
                <Button onClick={() => setModalOpen(true)}>
                  <Plus size={15} /> Add a repository
                </Button>
              }
            />
          ) : filtered.length === 0 ? (
            <EmptyState
              icon={Search}
              title="No repositories match your search"
              description="Try a different name, source path, or project type."
            />
          ) : (
            <div className="space-y-2.5">
              {filtered.map((project) => (
                <RepositoryRow key={project.project_id} project={project} />
              ))}
            </div>
          )}
        </div>
      </div>

      <NewRepositoryModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        onIngested={handleIngested}
      />
    </div>
  );
}
