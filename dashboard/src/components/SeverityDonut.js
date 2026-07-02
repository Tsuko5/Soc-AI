import React from "react";
import { ResponsiveContainer, PieChart, Pie, Cell } from "recharts";
import { Panel } from "./Panel";
import { SEV, SEV_ORDER } from "../lib/severity";

export default function SeverityDonut({ s24 }) {
  const data = SEV_ORDER
    .map((k) => ({ name: k, value: s24?.[k] || 0, hex: SEV[k].hex }))
    .filter((d) => d.value > 0);

  const total = data.reduce((a, d) => a + d.value, 0);

  return (
    <Panel title="Severity split" subtitle="Last 24 hours" className="col-span-12 sm:col-span-6 lg:col-span-2">
      <div className="relative h-56">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data.length ? data : [{ name: "none", value: 1, hex: "#1F2E40" }]}
              dataKey="value" innerRadius={52} outerRadius={78}
              paddingAngle={data.length > 1 ? 3 : 0} stroke="none" startAngle={90}
              endAngle={-270}
            >
              {(data.length ? data : [{ hex: "#1F2E40" }]).map((d, i) => (
                <Cell key={i} fill={d.hex} />
              ))}
            </Pie>
          </PieChart>
        </ResponsiveContainer>
        <div className="pointer-events-none absolute inset-0 grid place-items-center">
          <div className="text-center">
            <p className="font-display text-3xl font-bold tabular-nums text-ink">{total}</p>
            <p className="font-mono text-[10px] uppercase tracking-wider text-faint">alerts</p>
          </div>
        </div>
      </div>
      <ul className="mt-2 grid grid-cols-2 gap-1.5">
        {SEV_ORDER.map((k) => (
          <li key={k} className="flex items-center gap-2 text-xs">
            <span className="h-2 w-2 rounded-full" style={{ background: SEV[k].hex }} />
            <span className="text-muted">{SEV[k].label}</span>
            <span className="ml-auto font-mono tabular-nums text-faint">{s24?.[k] || 0}</span>
          </li>
        ))}
      </ul>
    </Panel>
  );
}
