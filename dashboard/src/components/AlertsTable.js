import React from "react";
import { Eye, Inbox, ChevronLeft, ChevronRight } from "lucide-react";
import { Panel } from "./Panel";
import { SEV, SEV_ORDER, sevOf } from "../lib/severity";

function Chip({ severity }) {
  const s = SEV[severity] || SEV.PENDING;
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-md border px-2 py-0.5 font-mono text-[10px] font-semibold tracking-wide ${s.chip}`}>
      <span className={`h-1.5 w-1.5 rounded-full ${s.dot}`} />
      {s.label}
    </span>
  );
}

function SkeletonRow() {
  return (
    <tr className="border-b border-hairline/60">
      {Array.from({ length: 7 }).map((_, i) => (
        <td key={i} className="px-4 py-3.5">
          <div className="h-3 w-full max-w-[120px] animate-pulse rounded bg-raised" />
        </td>
      ))}
    </tr>
  );
}

export default function AlertsTable({
  alerts, loading, filter, onFilter, onSelect,
  total, offset, limit, onPage, onExport,
}) {
  const page = Math.floor(offset / limit) + 1;
  const pages = Math.max(1, Math.ceil(total / limit));

  const filters = (
    <div className="flex flex-wrap items-center gap-1.5">
      {["", ...SEV_ORDER].map((sev) => {
        const on = filter === sev;
        return (
          <button
            key={sev || "ALL"}
            onClick={() => onFilter(sev)}
            className={`rounded-md px-2.5 py-1 font-mono text-[11px] font-semibold tracking-wide transition-colors ${
              on
                ? "bg-signal text-void"
                : "border border-hairline bg-abyss text-muted hover:border-signal/40 hover:text-ink"
            }`}
          >
            {sev || "ALL"}
          </button>
        );
      })}
      <button
        onClick={onExport}
        className="ml-1 rounded-md border border-hairline bg-abyss px-2.5 py-1 font-mono text-[11px] font-semibold tracking-wide text-muted transition-colors hover:border-signal/40 hover:text-ink"
      >
        EXPORT
      </button>
    </div>
  );

  return (
    <Panel
      title="Alert feed"
      subtitle={`${total} alert${total !== 1 ? "s" : ""}`}
      right={filters}
      className="col-span-12"
    >
      <div className="-mx-2 overflow-x-auto">
        <table className="w-full min-w-[760px] border-collapse">
          <thead>
            <tr className="text-left font-mono text-[10px] uppercase tracking-wider text-faint">
              <th className="px-4 py-2 font-medium">Severity</th>
              <th className="px-4 py-2 font-medium">Rule</th>
              <th className="px-4 py-2 font-medium">Detection</th>
              <th className="px-4 py-2 font-medium">Source IP</th>
              <th className="px-4 py-2 font-medium">MITRE</th>
              <th className="px-4 py-2 font-medium">Conf.</th>
              <th className="px-4 py-2 font-medium">Time</th>
            </tr>
          </thead>
          <tbody>
            {loading && alerts.length === 0
              ? Array.from({ length: 6 }).map((_, i) => <SkeletonRow key={i} />)
              : alerts.map((a) => (
                  <tr
                    key={a.id}
                    onClick={() => onSelect(a)}
                    className="group cursor-pointer border-b border-hairline/60 transition-colors hover:bg-raised/50"
                  >
                    <td className="px-4 py-3.5"><Chip severity={sevOf(a)} /></td>
                    <td className="px-4 py-3.5 font-mono text-xs text-faint">{a.rule_id}</td>
                    <td className="px-4 py-3.5 text-sm text-ink">{a.rule_name}</td>
                    <td className="px-4 py-3.5 font-mono text-xs text-signal">{a.source_ip || "—"}</td>
                    <td className="px-4 py-3.5">
                      {a.mitre_id ? (
                        <span className="rounded border border-hairline bg-abyss px-1.5 py-0.5 font-mono text-[10px] text-muted">
                          {a.mitre_id}
                        </span>
                      ) : <span className="text-faint">—</span>}
                    </td>
                    <td className="px-4 py-3.5 font-mono text-xs tabular-nums text-muted">
                      {a.confidence != null ? `${a.confidence}%` : "—"}
                    </td>
                    <td className="px-4 py-3.5 font-mono text-[11px] text-faint">
                      <span className="inline-flex items-center gap-2">
                        {a.created_at?.replace("T", " ").slice(0, 19) || "—"}
                        <Eye size={13} className="text-faint opacity-0 transition-opacity group-hover:opacity-100" />
                      </span>
                    </td>
                  </tr>
                ))}
          </tbody>
        </table>
      </div>

      {!loading && alerts.length === 0 && (
        <div className="flex flex-col items-center gap-2 py-14 text-center">
          <Inbox size={28} className="text-faint" />
          <p className="text-sm text-muted">No alerts match this view.</p>
          <p className="font-mono text-xs text-faint">
            Drop a log file into <span className="text-signal">/logs</span> to start detecting.
          </p>
        </div>
      )}

      <footer className="mt-4 flex items-center justify-between border-t border-hairline/60 pt-4">
        <span className="font-mono text-[11px] text-faint">
          Page {page} / {pages}
        </span>
        <div className="flex items-center gap-1">
          <button
            disabled={offset === 0}
            onClick={() => onPage(Math.max(0, offset - limit))}
            className="grid h-8 w-8 place-items-center rounded-md border border-hairline text-muted transition-colors hover:text-ink disabled:opacity-30"
          >
            <ChevronLeft size={16} />
          </button>
          <button
            disabled={offset + limit >= total}
            onClick={() => onPage(offset + limit)}
            className="grid h-8 w-8 place-items-center rounded-md border border-hairline text-muted transition-colors hover:text-ink disabled:opacity-30"
          >
            <ChevronRight size={16} />
          </button>
        </div>
      </footer>
    </Panel>
  );
}
