import React from "react";

export function Panel({ title, subtitle, right, children, className = "" }) {
  return (
    <section
      className={`animate-fade-up rounded-2xl border border-hairline bg-panel p-5 shadow-panel ${className}`}
    >
      {(title || right) && (
        <header className="mb-4 flex items-start justify-between gap-3">
          <div>
            {title && (
              <h3 className="font-display text-sm font-semibold text-ink">{title}</h3>
            )}
            {subtitle && (
              <p className="mt-0.5 font-mono text-[10px] uppercase tracking-wider text-faint">
                {subtitle}
              </p>
            )}
          </div>
          {right}
        </header>
      )}
      {children}
    </section>
  );
}
