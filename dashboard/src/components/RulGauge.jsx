import React from 'react';

export const DISPLAY_MAX_RUL = 125;

/**
 * Horizontal bar gauge for Remaining Useful Life.
 * Fills to at most `maxRul` (display setting = 125), while always displaying
 * the real predicted RUL value.
 */
export default function RulGauge({
  rul,
  maxRul = DISPLAY_MAX_RUL,
  thresholds = { CRITICAL: 30, WARNING: 60 },
}) {
  const pct = rul != null ? Math.min(Math.max(rul, 0) / maxRul, 1) * 100 : 0;

  let barColor = 'var(--ok)';
  if (rul != null) {
    if (rul <= thresholds.CRITICAL) barColor = 'var(--crit)';
    else if (rul <= thresholds.WARNING) barColor = 'var(--warn)';
  }

  return (
    <div className="card" style={{ flex: 1 }}>
      <p className="label">Remaining Useful Life</p>

      <p style={{
        color: barColor,
        fontSize: '40px',
        fontWeight: 700,
        fontFamily: 'var(--font-mono)',
        margin: '8px 0',
        transition: 'color 0.4s',
      }}>
        {rul != null ? `${Number(rul).toFixed(1)} cyc` : '—'}
      </p>

      <div style={{
        height: '6px',
        background: 'var(--surface-2)',
        borderRadius: '3px',
        overflow: 'hidden',
      }}>
        <div style={{
          height: '100%',
          width: `${pct}%`,
          background: barColor,
          borderRadius: '3px',
          transition: 'width 0.5s ease, background 0.4s ease',
        }} />
      </div>

      <p style={{ color: 'var(--muted)', fontSize: '11px', marginTop: '6px' }}>
        {Math.round(pct)}% of {maxRul}-cycle display scale
      </p>
    </div>
  );
}
