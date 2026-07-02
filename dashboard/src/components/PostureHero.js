import React from "react";
import { ShieldCheck, Radar } from "lucide-react";
import { computePosture } from "../lib/severity";

// The one bold element: a live-computed threat posture with a pulsing ring
// whose colour tracks the worst active severity. Everything else stays quiet.
export default function PostureHero({ stats }) {
  const s24 = stats?.last_24h;
  const posture = computePosture(s24);
  const active = posture.key !== "NOMINAL";
  const c = posture.hex;

  return (
    <section
      className="relative overflow-hidden rounded-2xl border border-hairline bg-panel shadow-panel animate-fade-up"
      style={{ animationDelay: "40ms" }}
    >
      {/* faint grid + a slow vertical scan line */}
      <div className="pointer-events-none absolute inset-0 bg-grid bg-grid opacity-40" />
      <div
        className="pointer-events-none absolute inset-x-0 top-0 h-24 opacity-20 animate-sweep"
        style={{ background: `linear-gradient(180deg, transparent, ${c}, transparent)` }}
      />

      <div className="relative flex flex-col gap-6 p-6 md:flex-row md:items-center md:justify-between">
        <div className="flex items-center gap-5">
          {/* Pulsing status ring */}
          <div className="relative grid h-20 w-20 shrink-0 place-items-center">
            <span
              className="absolute inset-0 rounded-full animate-pulse-ring"
              style={{ boxShadow: `0 0 0 2px ${c}` }}
            />
            <span
              className="absolute inset-2 rounded-full opacity-20"
              style={{ background: c }}
            />
            <div
              className="relative grid h-14 w-14 place-items-center rounded-full border"
              style={{ borderColor: c, color: c }}
            >
              {active ? <Radar size={26} /> : <ShieldCheck size={26} />}
            </div>
          </div>

          <div>
            <p className="font-mono text-[11px] uppercase tracking-[0.25em] text-faint">
              Threat posture
            </p>
            <h2
              className="font-display text-3xl font-bold leading-tight md:text-4xl"
              style={{ color: c }}
            >
              {posture.title}
            </h2>
            <p className="mt-1 max-w-md text-sm text-muted">{posture.blurb}</p>
          </div>
        </div>

        {/* Compact severity readout */}
        <div className="grid grid-cols-3 gap-3 sm:grid-cols-3">
          <Readout label="Critical" value={s24?.CRITICAL} hex="#FF3B5C" />
          <Readout label="High"     value={s24?.HIGH}     hex="#FF8442" />
          <Readout label="24h total" value={s24?.total}   hex="#22D3EE" />
        </div>
      </div>
    </section>
  );
}

function Readout({ label, value, hex }) {
  return (
    <div className="rounded-xl border border-hairline bg-abyss/60 px-4 py-3 text-center">
      <p
        key={value}
        className="animate-count font-display text-2xl font-bold tabular-nums"
        style={{ color: hex }}
      >
        {value ?? "—"}
      </p>
      <p className="mt-0.5 font-mono text-[10px] uppercase tracking-wider text-faint">
        {label}
      </p>
    </div>
  );
}
