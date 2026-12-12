import React from "react";
import type { PerformanceSummaryResponse } from "../../shared/observability-contracts.js";

export function PerformanceView({ performance }: { performance: PerformanceSummaryResponse | null }) {
  const entries = performance ? Object.entries(performance.metrics) : [];
  return (
    <section className="act-performance" aria-label="Performance">
      <h3 className="act-section-title">Performance Summary</h3>
      {entries.length === 0 ? (
        <p className="act-muted">No local performance metrics recorded.</p>
      ) : (
        <table className="act-table">
          <thead>
            <tr>
              <th>Metric</th>
              <th>Count</th>
              <th>Min (ms)</th>
              <th>Mean (ms)</th>
              <th>Median (ms)</th>
              <th>Max (ms)</th>
            </tr>
          </thead>
          <tbody>
            {entries.map(([name, s]) => (
              <tr key={name}>
                <td>{name}</td>
                <td>{s.count}</td>
                <td>{s.minimum.toFixed(1)}</td>
                <td>{s.mean.toFixed(1)}</td>
                <td>{s.median.toFixed(1)}</td>
                <td>{s.maximum.toFixed(1)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
