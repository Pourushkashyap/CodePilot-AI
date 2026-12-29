import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Compass, MessagesSquare, Plus, RefreshCw } from "lucide-react";
import Button from "../../components/ui/Button.jsx";
import { ErrorAlert, EmptyState, Skeleton } from "../../components/ui/Feedback.jsx";
import { Badge } from "../../components/ui/Badge.jsx";
import RepositoryRow from "../repositories/RepositoryRow.jsx";
import NewRepositoryModal from "../repositories/NewRepositoryModal.jsx";
import { useProjects } from "../repositories/useProjects.js";
import { lastProjectStorage } from "../../lib/tokenStorage.js";

export default function DashboardPage() {
  const { projects, loading, error, reload } = useProjects();
  const [modalOpen, setModalOpen] = useState(false);
  const navigate = useNavigate();

  function handleIngested(result) {
    setModalOpen(false);
    reload();
    if (result?.project_id) {
      lastProjectStorage.set(result.project_id);
      navigate(`/workspace/${result.project_id}`);
    }
  }

  const recent = projects.slice(0, 6);
  const mostRecent = projects[0];

  return (
    <div className="flex-1 overflow-y-auto min-h-0">
      <div className="max-w-5xl mx-auto px-5 sm:px-8 py-8 sm:py-10">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-[26px] font-semibold text-primary tracking-tight">Overview</h1>
            <p className="text-secondary-text text-[14px] mt-1">
              Your repositories and the conversations grounded in them.
            </p>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <Button
              variant="secondary"
              disabled={!mostRecent}
              onClick={() => mostRecent && navigate(`/workspace/${mostRecent.project_id}`)}
            >
              <MessagesSquare size={15} /> Open workspace
            </Button>
            <Button onClick={() => setModalOpen(true)}>
              <Plus size={15} /> Add repository
            </Button>
          </div>
        </div>

        <div className="mt-8">
          <ErrorAlert message={error} className="mb-4" />
          {error && (
            <Button variant="ghost" size="sm" onClick={reload} className="mb-2">
              <RefreshCw size={13} /> Retry
            </Button>
          )}

          {loading ? (
            <div className="space-y-2.5" aria-label="Loading repositories">
              {[0, 1, 2].map((i) => (
                <Skeleton key={i} className="h-[64px]" />
              ))}
            </div>
          ) : projects.length === 0 && !error ? (
            <EmptyState
              icon={Compass}
              title="Point CodePilot at a repository"
              description="Add a local path or a public GitHub URL. CodePilot scans, parses, and embeds it, then you can ask questions grounded in the actual code."
              action={
                <Button onClick={() => setModalOpen(true)}>
                  <Plus size={15} /> Add your first repository
                </Button>
              }
            />
          ) : (
            <>
              <div className="flex items-center gap-2.5 mb-3">
                <h2 className="text-[13px] font-semibold uppercase tracking-wide text-secondary-text">
                  Recent repositories
                </h2>
                <Badge>{projects.length}</Badge>
              </div>
              <div className="space-y-2.5">
                {recent.map((project) => (
                  <RepositoryRow key={project.project_id} project={project} />
                ))}
              </div>
              {projects.length > recent.length && (
                <p className="text-[12.5px] text-faint mt-4">
                  Showing {recent.length} of {projects.length} —{" "}
                  <button
                    type="button"
                    onClick={() => navigate("/repositories")}
                    className="text-accent-text hover:text-accent font-medium"
                  >
                    view all repositories
                  </button>
                </p>
              )}
            </>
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
