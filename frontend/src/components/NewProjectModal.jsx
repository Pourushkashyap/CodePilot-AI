import React, { useState } from "react";
import { X, Loader2, FolderGit2 } from "lucide-react";
import { FaGithub } from "react-icons/fa";

export default function NewProjectModal({ onClose, onSubmit }) {
  const [source, setSource] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const isUrl = /^https?:\/\//.test(source.trim());

  async function handleSubmit(e) {
    e.preventDefault();
    if (!source.trim()) return;
    setError("");
    setLoading(true);
    try {
      await onSubmit(source.trim());
    } catch (err) {
      setError(err?.response?.data?.detail || "Couldn't ingest this repository.");
      setLoading(false);
    }
  }

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm px-4">
      <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm px-4">
        <div className="flex items-center justify-between px-5 py-4 border-b border-hairline">
          <h2 className="font-display font-semibold text-[15px] text-ink">Add a repository</h2>
          <button
            onClick={onClose}
            className="text-faint hover:text-ink transition-colors p-1 rounded-md hover:bg-panelhover"
          >
            <X size={16} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-5 space-y-4">
          <div>
            <label className="block text-[12.5px] font-medium text-muted mb-1.5">
              Local path or GitHub URL
            </label>
            <div className="relative">
              <div className="absolute left-3 top-1/2 -translate-y-1/2 text-faint">
                {isUrl ? <FaGithub size={15} /> : <FolderGit2 size={15} />}
              </div>
              <input
                autoFocus
                value={source}
                onChange={(e) => setSource(e.target.value)}
                placeholder="D:\Projects\my-app  or  https://github.com/user/repo"
                className="w-full bg-base border border-hairline rounded-lg pl-9 pr-3.5 py-2.5 text-[13.5px] font-mono text-ink placeholder:text-faint focus:border-amber focus:ring-1 focus:ring-amber/40 transition-colors outline-none"
              />
            </div>
            <p className="text-[11.5px] text-faint mt-2 leading-relaxed">
              Already-ingested sources resume instantly — nothing gets re-scanned.
            </p>
          </div>

          {error && (
            <div className="text-[13px] text-red-400 bg-red-950/30 border border-red-900/40 rounded-lg px-3 py-2">
              {error}
            </div>
          )}

          <div className="flex items-center gap-2 pt-1">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 text-[13.5px] font-medium text-muted hover:text-ink py-2.5 rounded-lg hover:bg-panelhover transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading || !source.trim()}
              className="flex-1 flex items-center justify-center gap-2 bg-amber hover:bg-amber-dim disabled:opacity-50 text-base font-semibold text-[13.5px] rounded-lg py-2.5 transition-colors"
            >
              {loading ? <Loader2 size={15} className="animate-spin" /> : "Ingest repository"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
