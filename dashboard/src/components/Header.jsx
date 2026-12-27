import React from 'react';

/** Top bar: project title, active subset, and live/offline status dot */
export default function Header({ isLive, subsetId, loadedSubsets = [], onSubsetChange }) {
  return (
    <header style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      padding: '0 24px',
      height: '56px',
      background: 'var(--surface)',
      borderBottom: '1px solid var(--border)',
      flexShrink: 0,
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <span style={{ color: 'var(--white)', fontWeight: 600, fontSize: '15px' }}>
          Smart Factory
        </span>
        <span style={{ color: 'var(--muted)', fontSize: '13px' }}>
          Predictive Maintenance
        </span>

        {loadedSubsets.length > 1 ? (
          <select
            value={subsetId}
            onChange={(e) => onSubsetChange?.(e.target.value)}
            style={{
              background: 'var(--surface-2)',
              color: 'var(--white)',
              border: '1px solid var(--border)',
              borderRadius: 'var(--radius)',
              padding: '2px 8px',
              fontSize: '12px',
              fontFamily: 'var(--font-mono)',
            }}
          >
            {loadedSubsets.map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        ) : (
          <span style={{
            color: 'var(--muted)',
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius)',
            padding: '2px 8px',
            fontSize: '11px',
            fontFamily: 'var(--font-mono)',
          }}>
            {subsetId}
          </span>
        )}
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
        <span style={{
          width: '8px',
          height: '8px',
          borderRadius: '50%',
          background: isLive ? 'var(--ok)' : 'var(--muted)',
          boxShadow: isLive ? '0 0 6px var(--ok)' : 'none',
          display: 'inline-block',
          transition: 'background 0.3s',
        }} />
        <span style={{ color: isLive ? 'var(--ok)' : 'var(--muted)', fontSize: '12px', letterSpacing: '0.05em' }}>
          {isLive ? 'LIVE' : 'OFFLINE'}
        </span>
      </div>
    </header>
  );
}
