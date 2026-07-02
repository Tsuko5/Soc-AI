import React from "react";
import { Panel } from "./Panel";
import { SEV } from "../lib/severity";

export default function TopSources({ sources }) {
  const list = sources || [];
  const max = Math.max(1, ...list.map((s) => s.count));

  return (
    <Panel title="Top sources" subtitle="Most active IPs" className="col-span-12 sm:col-span-6 lg:col-span-3">
      {list.length === 0 ? (
        <p className="py-10 text-center text-xs text-faint">No source activity yet.</p>
      ) : (
        <ul className="space-y-3">
          {list.map((s) => {
            const sev = SEV[s.severity] || SEV.INFO;
            return (
              <li key={s.ip} className="group">
                <div className="mb-1 flex items-center justify-between">
                  <span className="font-mono text-xs text-ink">{s.ip}</span>
                  <span className="font-mono text-[11px] tabular-nums text-faint">
                    {s.count}
                  </span>
                </div>
                <div className="h-1.5 w-full overflow-hidden rounded-full bg-abyss">
                  <div
                    className="h-full rounded-full transition-all duration-700"
                    style={{ width: `${(s.count / max) * 100}%`, background: sev.hex }}
                  />
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </Panel>
  );
}
