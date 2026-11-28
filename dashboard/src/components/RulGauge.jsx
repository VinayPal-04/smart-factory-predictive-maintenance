import React from 'react';

/**
 * Horizontal bar gauge for Remaining Useful Life.
 * Bar color transitions green -> amber -> red as RUL drops.
 *
 * @param {number} rul      - current RUL value
 * @param {number} maxRul   - upper bound for the gauge (default 130 cycles)
 */
export default function RulGauge({ rul, maxRul = 130 }) {
  const pct = rul != null ? Math.min(rul / maxRul, 1) * 100 : 0;

  // Color follows the same thresholds as the backend risk classifier
  let barColor = 'var(--ok)';
  if (rul <= 30) barColor = 'var(--crit)';
  else if (rul <= 60) barColor = 'var(--warn)';

  return (
    <div className="card" style={{ flex: 1 }}>
      <p className="label">Remaining Useful Life</p>

      {/* Large RUL number */}
      <p style={{
        color: barColor,
        fontSize: '40px',
        fontWeight: 700,
        fontFamily: 'var(--font-mono)',
        margin: '8px 0',
        transition: 'color 0.4s',
      }}>
        {rul != null ? `${rul} cyc` : '—'}
      </p>

      {/* Bar track */}
      <div style={{
        height: '6px',
        background: 'var(--surface-2)',
        borderRadius: '3px',
        overflow: 'hidden',
      }}>
        {/* Filled portion */}
        <div style={{
          height: '100%',
          width: `${pct}%`,
          background: barColor,
          borderRadius: '3px',
          transition: 'width 0.5s ease, background 0.4s ease',
        }} />
      </div>

      <p style={{ color: 'var(--muted)', fontSize: '11px', marginTop: '6px' }}>
        {Math.round(pct)}% of estimated service life remaining
      </p>
    </div>
  );
}
