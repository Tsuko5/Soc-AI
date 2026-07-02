import React from "react";
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid,
} from "recharts";
import { Panel } from "./Panel";

function TipBox({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const total = payload.find((p) => p.dataKey === "total")?.value ?? 0;
  const threats = payload.find((p) => p.dataKey === "threats")?.value ?? 0;
  return (
    <div className="rounded-lg border border-hairline bg-void/95 px-3 py-2 text-xs shadow-glow">
      <p className="font-mono text-faint">{label}</p>
      <p className="mt-1 text-ink">
        <span className="text-signal">{total}</span> alerts
      </p>
      <p className="text-high">{threats} high / critical</p>
    </div>
  );
}

export default function VolumeChart({ data }) {
  const series = data?.length ? data : [];
  return (
    <Panel title="Alert volume" subtitle="Last 24 hours" className="col-span-12 lg:col-span-7">
      <div className="h-56 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={series} margin={{ top: 8, right: 8, left: -18, bottom: 0 }}>
            <defs>
              <linearGradient id="gTotal" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#22D3EE" stopOpacity={0.5} />
                <stop offset="100%" stopColor="#22D3EE" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="gThreat" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#FF3B5C" stopOpacity={0.45} />
                <stop offset="100%" stopColor="#FF3B5C" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="#1F2E40" strokeDasharray="3 3" vertical={false} />
            <XAxis
              dataKey="hour" tickLine={false} axisLine={false}
              tick={{ fill: "#5D6F86", fontSize: 10, fontFamily: "JetBrains Mono" }}
              interval={3}
            />
            <YAxis
              tickLine={false} axisLine={false} allowDecimals={false} width={34}
              tick={{ fill: "#5D6F86", fontSize: 10, fontFamily: "JetBrains Mono" }}
            />
            <Tooltip content={<TipBox />} cursor={{ stroke: "#22D3EE", strokeOpacity: 0.25 }} />
            <Area type="monotone" dataKey="total" stroke="#22D3EE" strokeWidth={2}
                  fill="url(#gTotal)" />
            <Area type="monotone" dataKey="threats" stroke="#FF3B5C" strokeWidth={2}
                  fill="url(#gThreat)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </Panel>
  );
}
