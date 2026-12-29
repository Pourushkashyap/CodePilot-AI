import React, { useState } from "react";
import { FolderGit2, Globe, Loader2 } from "lucide-react";
import { Modal } from "../../components/ui/Modal.jsx";
import { TextField } from "../../components/ui/TextField.jsx";
import Button from "../../components/ui/Button.jsx";
import IngestError from "./IngestError.jsx";
import { parseIngestError } from "./ingestError.js";
import { projectApi } from "../../services/api/projects.api.js";

/**
 * Ingest dialog. POST /ingest is synchronous on the backend (clone/scan/
 * parse/embed in one request), so there is no progress to poll — the modal
 * says so honestly and shows an indeterminate loading state.
 */
export default function NewRepositoryModal({ open, onClose, onIngested }) {
  const [source, setSource] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const trimmed = source.trim();
  const isUrl = /^https?:\/\//.test(trimmed) || trimmed.startsWith("git@");

  async function handleSubmit(e) {
    e.preventDefault();
    if (!trimmed || loading) return;
    setError(null);
    setLoading(true);
    try {
      const result = await projectApi.ingest(trimmed);
      setSource("");
      onIngested?.(result);
    } catch (err) {
      setError(parseIngestError(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <Modal open={open} onClose={onClose} title="Add a repository" labelledBy="new-repo-title">
      <form onSubmit={handleSubmit} className="p-5 space-y-4">
        <TextField
          label="Local path or GitHub URL"
          name="source"
          autoFocus
          value={source}
          onChange={(e) => setSource(e.target.value)}
          placeholder="D:\Projects\my-app  or  https://github.com/user/repo"
          className="[&_input]:font-mono [&_input]:text-[13.5px]"
          leadingIcon={
            <span className="absolute left-3 top-1/2 -translate-y-1/2 text-faint pointer-events-none">
              {isUrl ? <Globe size={15} /> : <FolderGit2 size={15} />}
            </span>
          }
        />
        <p className="text-[11.5px] text-faint leading-relaxed -mt-2">
          Indexing runs in a single pass and can take a while for large repositories.
          Already-added sources resume instantly — nothing gets re-scanned.
        </p>

        <IngestError error={error} />

        <div className="flex items-center gap-2 pt-1">
          <Button type="button" variant="ghost" onClick={onClose} disabled={loading} className="flex-1">
            Cancel
          </Button>
          <Button type="submit" disabled={loading || !trimmed} className="flex-1">
            {loading ? (
              <>
                <Loader2 size={15} className="animate-spin" /> Indexing…
              </>
            ) : (
              "Ingest repository"
            )}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
