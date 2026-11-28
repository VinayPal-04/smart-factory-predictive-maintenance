import React from 'react';

// Map risk level to status dot color and icon
const RISK_COLOR = { HEALTHY: 'var(--ok)', WARNING: 'var(--warn)', CRITICAL: 'var(--crit)' };
const RISK_ICON  = { HEALTHY: '●', WARNING: '▲', CRITICAL: '■' };

/**
 * Sidebar list of all active engines.
 * Each row shows a color-coded status icon and the engine ID.
 */
export default function EngineList({ engines, selectedId, onSelect }) {
  return (
    <aside style={{
      width: '180px',
      minWidth: '180px',
      borderRight: '1px solid var(--border)',
      overflowY: 'auto',
      padding: '12px 8px',
      flexShrink: 0,
    }}>
      <p className="label" style={{ padding: '0 8px 10px' }}>Engines</p>

      {engines.length === 0 && (
        <p style={{ color: 'var(--muted)', padding: '0 8px', fontSize: '12px' }}>
          Waiting for simulator…
        </p>
      )}

      {engines.map((eng) => {
        const isSelected = eng.engine_id === selectedId;
        const color = RISK_COLOR[eng.risk_level] ?? 'var(--muted)';
        const icon  = RISK_ICON[eng.risk_level]  ?? '●';

        return (
          <button
            key={eng.engine_id}
            onClick={() => onSelect(eng.engine_id)}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              width: '100%',
              padding: '8px 10px',
              borderRadius: 'var(--radius)',
              background: isSelected ? 'var(--surface-2)' : 'transparent',
              border: isSelected ? '1px solid var(--border)' : '1px solid transparent',
              color: isSelected ? 'var(--white)' : 'var(--text)',
              textAlign: 'left',
              fontSize: '13px',
              fontFamily: 'var(--font-mono)',
              marginBottom: '2px',
            }}
          >
            <span style={{ color, fontSize: '10px' }}>{icon}</span>
            E-{String(eng.engine_id).padStart(3, '0')}
          </button>
        );
      })}
    </aside>
  );
}
