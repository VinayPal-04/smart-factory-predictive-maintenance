import React from 'react';

// Badge appearance per risk level
const CONFIG = {
  HEALTHY:  { color: 'var(--ok)',   bg: '#0d1f14', icon: '●', label: 'Healthy'  },
  WARNING:  { color: 'var(--warn)', bg: '#1f1a0d', icon: '▲', label: 'Warning'  },
  CRITICAL: { color: 'var(--crit)', bg: '#1f0d0d', icon: '■', label: 'Critical' },
};

/** Colored badge showing the current risk classification and cycle number */
export default function RiskBadge({ risk, cycle }) {
  const cfg = CONFIG[risk] ?? CONFIG.HEALTHY;

  return (
    <div className="card" style={{ flex: 1 }}>
      <p className="label">Risk Classification</p>

      {/* Badge pill */}
      <div style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '10px',
        background: cfg.bg,
        border: `1px solid ${cfg.color}`,
        borderRadius: 'var(--radius)',
        padding: '12px 18px',
        marginTop: '8px',
      }}>
        <span style={{ color: cfg.color, fontSize: '18px' }}>{cfg.icon}</span>
        <span style={{ color: cfg.color, fontWeight: 600, fontSize: '18px' }}>{cfg.label}</span>
      </div>

      {cycle != null && (
        <p style={{ color: 'var(--muted)', fontSize: '12px', marginTop: '8px' }}>
          Cycle {cycle}
        </p>
      )}
    </div>
  );
}
