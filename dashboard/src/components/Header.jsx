import React from 'react';

/** Top bar: project title + live/offline status dot */
export default function Header({ isLive }) {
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
      <div>
        <span style={{ color: 'var(--white)', fontWeight: 600, fontSize: '15px' }}>
          Smart Factory
        </span>
        <span style={{ color: 'var(--muted)', marginLeft: '10px', fontSize: '13px' }}>
          Predictive Maintenance
        </span>
      </div>

      {/* Live indicator — green pulse when WebSocket is connected */}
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
