import React, { useState, useEffect, useCallback, useRef } from "react";
import { ShieldAlert, RefreshCw, Wifi, WifiOff } from "lucide-react";
import { getAlerts, getStats, getExport } from "./lib/api";
import PostureHero from "./components/PostureHero";
import StatStrip from "./components/StatStrip";
import VolumeChart from "./components/VolumeChart";
import SeverityDonut from "./components/SeverityDonut";
import TopSources from "./components/TopSources";
import AlertsTable from "./components/AlertsTable";
import AlertModal from "./components/AlertModal";

const LIMIT = 20;

function Clock() {
  const [now, setNow] = useState(new Date());
  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(id);
  }, []);
  return (
    <span className="hidden font-mono text-xs tabular-nums text-faint sm:inline">
      {now.toISOString().slice(11, 19)} UTC
    </span>
  );
}

export default function App() {
  const [alerts, setAlerts] = useState([]);
  const [stats, setStats] = useState(null);
  const [selected, setSelected] = useState(null);
  const [filter, setFilter] = useState("");
  const [offset, setOffset] = useState(0);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [online, setOnline] = useState(true);
  const first = useRef(true);

  const refresh = useCallback(async () => {
    if (first.current) setLoading(true);
    try {
      const [a, s] = await Promise.all([
        getAlerts({ severity: filter, limit: LIMIT, offset }),
        getStats(),
      ]);
      setAlerts(a.alerts);
      setTotal(a.total);
      setStats(s);
      setOnline(true);
    } catch (e) {
      setOnline(false);
    } finally {
      setLoading(false);
      first.current = false;
    }
  }, [filter, offset]);

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 5000);
    return () => clearInterval(id);
  }, [refresh]);

  const onFilter = (sev) => { setFilter(sev); setOffset(0); };

  const onExport = async () => {
    try {
      const data = await getExport(filter);
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "soc-ai-export.json";
      a.click();
      URL.revokeObjectURL(url);
    } catch { /* ignore */ }
  };

  return (
    <div className="min-h-screen bg-void bg-grid bg-grid text-ink">
      {/* Top bar */}
      <header className="sticky top-0 z-40 border-b border-hairline bg-abyss/80 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 md:px-6">
          <div className="flex items-center gap-3">
            <div className="grid h-9 w-9 place-items-center rounded-lg border border-signal/30 bg-signal/10 text-signal">
              <ShieldAlert size={20} />
            </div>
            <div className="leading-tight">
              <h1 className="font-display text-base font-bold tracking-tight text-ink">
                SOC<span className="text-signal">-AI</span>
              </h1>
              <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-faint">
                Autonomous alert triage
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Clock />
            <span
              className={`flex items-center gap-1.5 rounded-full border px-2.5 py-1 font-mono text-[10px] font-semibold uppercase tracking-wider ${
                online
                  ? "border-safe/30 bg-safe/10 text-safe"
                  : "border-crit/30 bg-crit/10 text-crit"
              }`}
            >
              {online ? <Wifi size={12} /> : <WifiOff size={12} />}
              {online ? (
                <>
                  <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-safe" /> live
                </>
              ) : "offline"}
            </span>
            <button
              onClick={refresh}
              className="grid h-8 w-8 place-items-center rounded-lg border border-hairline bg-panel text-muted transition-colors hover:text-signal"
              title="Refresh"
            >
              <RefreshCw size={15} className={loading ? "animate-spin text-signal" : ""} />
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-4 px-4 py-5 md:px-6 md:py-6">
        <PostureHero stats={stats} />
        <StatStrip stats={stats} />

        <div className="grid grid-cols-12 gap-4">
          <VolumeChart data={stats?.timeline} />
          <TopSources sources={stats?.top_sources} />
          <SeverityDonut s24={stats?.last_24h} />
        </div>

        <div className="grid grid-cols-12 gap-4">
          <AlertsTable
            alerts={alerts}
            loading={loading}
            filter={filter}
            onFilter={onFilter}
            onSelect={setSelected}
            total={total}
            offset={offset}
            limit={LIMIT}
            onPage={setOffset}
            onExport={onExport}
          />
        </div>

        <footer className="flex items-center justify-between pt-2 font-mono text-[10px] uppercase tracking-wider text-faint">
          <span>SOC-AI · local LLM triage via Ollama</span>
          <span>Sigma · MITRE ATT&CK</span>
        </footer>
      </main>

      {selected && <AlertModal alert={selected} onClose={() => setSelected(null)} />}
    </div>
  );
}
