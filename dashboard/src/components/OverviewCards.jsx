import React from 'react';

/** One stat card — reused four times in the header row */
function StatCard({ label, value, sub }) {
  return (
    <div className="card" style={{ flex: 1, minWidth: 0 }}>
      <p className="label">{label}</p>
      <p style={{
        color: 'var(--white)',
        fontSize: '28px',
        fontWeight: 700,
        fontFamily: 'var(--font-mono)',
        margin: '6px 0 2px',
      }}>
        {value}
      </p>
      {sub && <p style={{ color: 'var(--muted)', fontSize: '11px' }}>{sub}</p>}
    </div>
  );
}

/** Four summary cards shown at the top of the main panel */
export default function OverviewCards({
  engines,
  thresholds = { CRITICAL: 30, WARNING: 60 },
}) {
  if (!engines.length) return null;

  const critical = engines.filter(e => e.risk_level === 'CRITICAL').length;
  const warning  = engines.filter(e => e.risk_level === 'WARNING').length;
  const avgRul   = Math.round(
    engines.reduce((sum, e) => sum + (e.predicted_rul ?? 0), 0) / engines.length
  );

  return (
    <div style={{ display: 'flex', gap: '12px', marginBottom: '16px', flexWrap: 'wrap' }}>
      <StatCard label="Total Engines" value={engines.length} />
      <StatCard label="Critical"      value={critical}        sub={`RUL ≤ ${thresholds.CRITICAL} cycles`} />
      <StatCard label="Warning"       value={warning}         sub={`RUL ≤ ${thresholds.WARNING} cycles`} />
      <StatCard label="Avg RUL"       value={`${avgRul} cyc`} />
    </div>
  );
}
