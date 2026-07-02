import React from "react";
import { Flame, TriangleAlert, Gauge, Database, Hourglass } from "lucide-react";

function Stat({ icon: Icon, label, value, hex, delay }) {
  return (
    <div
      className="animate-fade-up flex items-center gap-3 rounded-xl border border-hairline bg-panel px-4 py-3 shadow-panel"
      style={{ animationDelay: `${delay}ms` }}
    >
      <div
        className="grid h-10 w-10 shrink-0 place-items-center rounded-lg"
        style={{ background: `${hex}1a`, color: hex }}
      >
        <Icon size={18} />
      </div>
      <div className="min-w-0">
        <p key={value} className="animate-count font-display text-xl font-bold tabular-nums text-ink">
          {value ?? "—"}
        </p>
        <p className="truncate font-mono text-[10px] uppercase tracking-wider text-faint">
          {label}
        </p>
      </div>
    </div>
  );
}

export default function StatStrip({ stats }) {
  const s = stats?.last_24h;
  return (
    <div className="grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-5">
      <Stat icon={Flame}         label="Critical 24h" value={s?.CRITICAL}          hex="#FF3B5C" delay={60} />
      <Stat icon={TriangleAlert} label="High 24h"     value={s?.HIGH}              hex="#FF8442" delay={90} />
      <Stat icon={Gauge}         label="Total 24h"    value={s?.total}             hex="#22D3EE" delay={120} />
      <Stat icon={Hourglass}     label="In triage"    value={stats?.pending_triage} hex="#FFB627" delay={150} />
      <Stat icon={Database}      label="All time"     value={stats?.all_time}      hex="#6E7E93" delay={180} />
    </div>
  );
}
