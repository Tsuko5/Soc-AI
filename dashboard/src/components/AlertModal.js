import React, { useState, useEffect } from "react";
import { X, Copy, Check, ExternalLink, Sparkles, ShieldCheck, Terminal } from "lucide-react";
import { SEV, sevOf } from "../lib/severity";

export default function AlertModal({ alert, onClose }) {
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const onKey = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  if (!alert) return null;
  const sev = SEV[sevOf(alert)] || SEV.PENDING;

  const copyLog = async () => {
    try {
      await navigator.clipboard.writeText(alert.raw_log || "");
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch { /* clipboard unavailable */ }
  };

  const meta = [
    ["Severity", alert.severity || "In triage"],
    ["Confidence", alert.confidence != null ? `${alert.confidence}%` : "—"],
    ["Source IP", alert.source_ip || "—"],
    ["User", alert.user || "—"],
    ["MITRE", alert.mitre_id || "—"],
    ["False-positive", alert.false_positive_risk || "—"],
  ];

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-void/80 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        className="max-h-[90vh] w-full max-w-2xl animate-fade-up overflow-y-auto rounded-2xl border border-hairline bg-panel shadow-glow"
        onClick={(e) => e.stopPropagation()}
      >
        {/* header */}
        <div className="relative flex items-start justify-between border-b border-hairline p-6">
          <div className="flex items-center gap-4">
            <div
              className="grid h-12 w-12 place-items-center rounded-xl border"
              style={{ borderColor: sev.hex, color: sev.hex, background: `${sev.hex}12` }}
            >
              <ShieldCheck size={22} />
            </div>
            <div>
              <p className="font-mono text-[11px] uppercase tracking-wider text-faint">
                {alert.rule_id}
              </p>
              <h2 className="font-display text-xl font-bold text-ink">{alert.rule_name}</h2>
            </div>
          </div>
          <button
            onClick={onClose}
            className="grid h-8 w-8 place-items-center rounded-md text-muted transition-colors hover:bg-raised hover:text-ink"
          >
            <X size={18} />
          </button>
        </div>

        <div className="space-y-5 p-6">
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
            {meta.map(([k, v]) => (
              <div key={k} className="rounded-lg border border-hairline bg-abyss/60 p-3">
                <p className="font-mono text-[10px] uppercase tracking-wider text-faint">{k}</p>
                <p className="mt-1 font-mono text-sm text-ink">{v}</p>
              </div>
            ))}
          </div>

          {alert.summary && (
            <div className="rounded-xl border border-signal/20 bg-signal/5 p-4">
              <p className="mb-1.5 flex items-center gap-1.5 font-mono text-[11px] font-semibold uppercase tracking-wider text-signal">
                <Sparkles size={13} /> LLM analysis
              </p>
              <p className="text-sm leading-relaxed text-ink">{alert.summary}</p>
            </div>
          )}

          {alert.recommendation && (
            <div className="rounded-xl border border-safe/20 bg-safe/5 p-4">
              <p className="mb-1.5 flex items-center gap-1.5 font-mono text-[11px] font-semibold uppercase tracking-wider text-safe">
                <ShieldCheck size={13} /> Recommended action
              </p>
              <p className="text-sm leading-relaxed text-ink">{alert.recommendation}</p>
            </div>
          )}

          {alert.raw_log && (
            <div className="overflow-hidden rounded-xl border border-hairline bg-void">
              <div className="flex items-center justify-between border-b border-hairline px-4 py-2">
                <p className="flex items-center gap-1.5 font-mono text-[11px] uppercase tracking-wider text-faint">
                  <Terminal size={13} /> Raw log
                </p>
                <button
                  onClick={copyLog}
                  className="flex items-center gap-1.5 rounded-md px-2 py-1 font-mono text-[11px] text-muted transition-colors hover:text-signal"
                >
                  {copied ? <Check size={13} /> : <Copy size={13} />}
                  {copied ? "Copied" : "Copy"}
                </button>
              </div>
              <pre className="overflow-x-auto whitespace-pre-wrap break-all p-4 font-mono text-xs leading-relaxed text-signal/90">
                {alert.raw_log}
              </pre>
            </div>
          )}

          {alert.mitre_id && (
            <a
              href={`https://attack.mitre.org/techniques/${alert.mitre_id.replace(".", "/")}/`}
              target="_blank" rel="noreferrer"
              className="inline-flex items-center gap-1.5 font-mono text-xs text-signal transition-colors hover:text-ink"
            >
              View {alert.mitre_id} on MITRE ATT&CK <ExternalLink size={13} />
            </a>
          )}
        </div>
      </div>
    </div>
  );
}
