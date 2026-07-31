import React, { useState } from "react";

const API_BASE = "http://localhost:8000";

const SAMPLE_CODE = `def divide(a, b):
    return a / b

print(divide(10, 0))
`;

function StatusPill({ status }) {
  const map = {
    idle: { label: "Idle", classes: "bg-neutral-800 text-neutral-400" },
    running: { label: "Running", classes: "bg-amber-500/10 text-amber-400 border border-amber-500/30" },
    awaiting_approval: { label: "Awaiting approval", classes: "bg-amber-500/10 text-amber-400 border border-amber-500/30" },
    applied: { label: "Patch applied", classes: "bg-emerald-500/10 text-emerald-400 border border-emerald-500/30" },
    rejected: { label: "Rejected", classes: "bg-neutral-800 text-neutral-400" },
    FAIL: { label: "Could not fix", classes: "bg-red-500/10 text-red-400 border border-red-500/30" },
    error: { label: "Error", classes: "bg-red-500/10 text-red-400 border border-red-500/30" },
  };
  const s = map[status] || map.idle;
  return (
    <span className={`px-2.5 py-1 rounded-full text-xs font-mono tracking-wide ${s.classes}`}>
      {s.label}
    </span>
  );
}

function Section({ title, children, defaultOpen = true }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="border border-neutral-800 rounded-lg overflow-hidden bg-neutral-900/60">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between px-4 py-3 text-left"
      >
        <span className="text-sm font-semibold text-neutral-200 tracking-wide">{title}</span>
        <span className="text-neutral-500 text-xs">{open ? "−" : "+"}</span>
      </button>
      {open && <div className="px-4 pb-4">{children}</div>}
    </div>
  );
}

const PIPELINE_STEPS = [
  "detect_error",
  "source_context",
  "diagnosis",
  "retriever",
  "patch_generator",
  "validation",
  "sandbox_test",
  "regression_test",
  "regression_analysis",
];

function PipelineTrace({ activeIndex }) {
  return (
    <div className="flex flex-wrap gap-2">
      {PIPELINE_STEPS.map((step, i) => (
        <div
          key={step}
          className={`px-2.5 py-1 rounded text-[11px] font-mono border ${
            i <= activeIndex
              ? "border-amber-500/40 text-amber-400 bg-amber-500/5"
              : "border-neutral-800 text-neutral-600"
          }`}
        >
          {step}
        </div>
      ))}
    </div>
  );
}

export default function DebuggerApp() {
  const [code, setCode] = useState(SAMPLE_CODE);
  const [filename, setFilename] = useState("sample.py");
  const [status, setStatus] = useState("idle");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [threadId, setThreadId] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);

  const runDebugAgent = async () => {
    setLoading(true);
    setStatus("running");
    setResult(null);
    setErrorMsg(null);

    try {
      const res = await fetch(`${API_BASE}/api/debug`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code, filename }),
      });
      const data = await res.json();

      if (data.status === "error") {
        setErrorMsg(data.message);
        setStatus("error");
      } else {
        setResult(data);
        setThreadId(data.thread_id);
        setStatus(data.status);
      }
    } catch (err) {
      setErrorMsg(String(err));
      setStatus("error");
    } finally {
      setLoading(false);
    }
  };

  const handleApproval = async (decision) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/approve`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ thread_id: threadId, decision }),
      });
      const data = await res.json();

      if (data.status === "error") {
        setErrorMsg(data.message);
        setStatus("error");
      } else {
        setResult((prev) => ({ ...prev, ...data }));
        setStatus(data.status);
      }
    } catch (err) {
      setErrorMsg(String(err));
      setStatus("error");
    } finally {
      setLoading(false);
    }
  };

  const patch = result?.patch || (result?.diff ? { modified_function: result.diff, summary: result.patch_summary } : null);

  return (
    <div className="min-h-screen bg-black text-neutral-200 font-sans">
      <div className="max-w-5xl mx-auto px-6 py-10">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-xl font-semibold text-neutral-100 tracking-tight">
              Self-Healing Debugger
            </h1>
            <p className="text-sm text-neutral-500 mt-1">
              Paste code with a bug. The agent detects, diagnoses, patches, and tests it.
            </p>
          </div>
          <StatusPill status={status} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Left: input */}
          <div className="space-y-4">
            <div className="border border-neutral-800 rounded-lg bg-neutral-900/60 overflow-hidden">
              <div className="flex items-center justify-between px-4 py-2.5 border-b border-neutral-800">
                <input
                  value={filename}
                  onChange={(e) => setFilename(e.target.value)}
                  className="bg-transparent text-sm font-mono text-neutral-400 focus:outline-none focus:text-amber-400 w-40"
                />
                <span className="text-[11px] text-neutral-600 font-mono">python</span>
              </div>
              <textarea
                value={code}
                onChange={(e) => setCode(e.target.value)}
                spellCheck={false}
                className="w-full h-72 bg-transparent px-4 py-3 font-mono text-sm text-neutral-300 focus:outline-none resize-none"
              />
            </div>

            <button
              onClick={runDebugAgent}
              disabled={loading}
              className="w-full py-2.5 rounded-lg bg-amber-500 text-black text-sm font-semibold tracking-wide hover:bg-amber-400 disabled:bg-neutral-800 disabled:text-neutral-500 transition-colors"
            >
              {loading ? "Working…" : "Run debug agent"}
            </button>

            {status !== "idle" && (
              <div className="border border-neutral-800 rounded-lg bg-neutral-900/60 p-4">
                <p className="text-[11px] text-neutral-500 mb-2 font-mono tracking-wide">PIPELINE</p>
                <PipelineTrace activeIndex={status === "running" ? 4 : PIPELINE_STEPS.length} />
              </div>
            )}
          </div>

          {/* Right: results */}
          <div className="space-y-4">
            {errorMsg && (
              <div className="border border-red-500/30 rounded-lg bg-red-500/5 p-4">
                <p className="text-sm font-semibold text-red-400 mb-1">Something went wrong</p>
                <p className="text-xs text-red-300/80 font-mono break-words">{errorMsg}</p>
              </div>
            )}

            {result?.error && (
              <Section title="Detected error">
                <div className="text-sm space-y-1 mt-1">
                  <p><span className="text-neutral-500">Type: </span>
                    <span className="text-red-400 font-mono">{result.error.error_type}</span>
                  </p>
                  <p><span className="text-neutral-500">Message: </span>
                    <span className="text-neutral-300 font-mono">{result.error.message}</span>
                  </p>
                  <p><span className="text-neutral-500">Location: </span>
                    <span className="text-neutral-300 font-mono">
                      {result.error.function_name}:{result.error.line_number}
                    </span>
                  </p>
                </div>
              </Section>
            )}

            {result?.diagnosis && (
              <Section title="Diagnosis">
                <div className="text-sm space-y-2 mt-1">
                  <p className="text-neutral-300">{result.diagnosis.summary}</p>
                  <p className="text-neutral-500 text-xs leading-relaxed">{result.diagnosis.root_cause}</p>
                  <p className="text-[11px] text-amber-400/80 font-mono">
                    confidence {Math.round(result.diagnosis.confidence * 100)}%
                  </p>
                </div>
              </Section>
            )}

            {patch && (
              <Section title="Proposed patch">
                <div className="space-y-2 mt-1">
                  <p className="text-sm text-neutral-300">{patch.summary}</p>
                  <pre className="bg-black border border-neutral-800 rounded-md p-3 text-xs font-mono text-emerald-400 overflow-x-auto whitespace-pre-wrap">
                    {patch.modified_function}
                  </pre>
                </div>
              </Section>
            )}

            {result?.test_result && (
              <Section title="Sandbox test">
                <div className="text-sm mt-1">
                  <span className={result.test_result.passed ? "text-emerald-400" : "text-red-400"}>
                    {result.test_result.passed ? "Passed" : "Failed"}
                  </span>
                  <span className="text-neutral-600 text-xs ml-2 font-mono">
                    exit code {result.test_result.exit_code}
                  </span>
                </div>
              </Section>
            )}

            {status === "awaiting_approval" && (
              <div className="border border-amber-500/40 rounded-lg bg-amber-500/5 p-4">
                <p className="text-sm font-semibold text-amber-400 mb-1">Review needed</p>
                <p className="text-xs text-neutral-400 mb-3">
                  This patch touches a sensitive file. Approve before it's applied.
                </p>
                <div className="flex gap-2">
                  <button
                    onClick={() => handleApproval("approve")}
                    disabled={loading}
                    className="flex-1 py-2 rounded-md bg-amber-500 text-black text-sm font-semibold hover:bg-amber-400 disabled:opacity-50"
                  >
                    Approve
                  </button>
                  <button
                    onClick={() => handleApproval("reject")}
                    disabled={loading}
                    className="flex-1 py-2 rounded-md border border-neutral-700 text-neutral-300 text-sm font-semibold hover:bg-neutral-800 disabled:opacity-50"
                  >
                    Reject
                  </button>
                </div>
              </div>
            )}

            {status === "applied" && (
              <div className="border border-emerald-500/30 rounded-lg bg-emerald-500/5 p-4">
                <p className="text-sm font-semibold text-emerald-400">Patch applied</p>
                <p className="text-xs text-neutral-500 mt-1">The fix was written back to the file.</p>
              </div>
            )}

            {status === "FAIL" && (
              <div className="border border-red-500/30 rounded-lg bg-red-500/5 p-4">
                <p className="text-sm font-semibold text-red-400">Could not fix automatically</p>
                <p className="text-xs text-neutral-500 mt-1">Retry limit reached. Manual review needed.</p>
              </div>
            )}

            {status === "rejected" && (
              <div className="border border-neutral-800 rounded-lg bg-neutral-900/60 p-4">
                <p className="text-sm font-semibold text-neutral-300">Patch rejected</p>
                <p className="text-xs text-neutral-500 mt-1">No changes were made to the file.</p>
              </div>
            )}

            {status === "idle" && !result && (
              <div className="border border-dashed border-neutral-800 rounded-lg p-8 text-center">
                <p className="text-sm text-neutral-600">Results will appear here once you run the agent.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}