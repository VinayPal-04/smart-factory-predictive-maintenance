import React, { useEffect, useRef, useState } from 'react';

const RISK_COLOR = { CRITICAL: 'var(--crit)', WARNING: 'var(--warn)' };
const MAX_ALERTS = 50; // keep last 50 alerts in memory

/**
 * Timestamped alert log — fires an entry whenever an engine crosses a risk threshold.
 * Deduplicates by engine_id + cycle to avoid repeated entries.
 *
 * @param {Array} engines - the full engines list (with latest status)
 */
export default function AlertLog({ engines }) {
  const [alerts, setAlerts]   = useState([]);
  const seenRef = useRef(new Set()); // tracks which engine+cycle combos were logged

  useEffect(() => {
    engines.forEach(eng => {
      // Only log WARNING and CRITICAL events
      if (eng.risk_level === 'HEALTHY') return;

      const key = `${eng.engine_id}-${eng.last_cycle}`;
      if (seenRef.current.has(key)) return; // already logged this cycle
      seenRef.current.add(key);

      const entry = {
        id:       key,
        engineId: eng.engine_id,
        cycle:    eng.last_cycle,
        risk:     eng.risk_level,
        rul:      eng.predicted_rul,
        time:     new Date().toLocaleTimeString(),
      };

      // Prepend new alert and cap at MAX_ALERTS
      setAlerts(prev => [entry, ...prev].slice(0, MAX_ALERTS));
    });
  }, [engines]);

  return (
    <div className="card" style={{ marginTop: '16px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
        <p className="label">Alert Log</p>
        <button
          onClick={() => { setAlerts([]); seenRef.current.clear(); }}
          style={{
            color: 'var(--muted)', fontSize: '11px',
            padding: '2px 8px', border: '1px solid var(--border)',
            borderRadius: 'var(--radius)',
          }}
        >
          Clear
        </button>
      </div>

      {alerts.length === 0 && (
        <p style={{ color: 'var(--muted)', fontSize: '12px' }}>No alerts yet.</p>
      )}

      <div style={{ maxHeight: '160px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '4px' }}>
        {alerts.map(a => (
          <div key={a.id} style={{
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            padding: '6px 8px',
            borderRadius: 'var(--radius)',
            background: 'var(--surface-2)',
            fontSize: '12px',
          }}>
            {/* Risk tag */}
            <span style={{
              color: RISK_COLOR[a.risk],
              fontWeight: 600,
              fontFamily: 'var(--font-mono)',
              fontSize: '11px',
              minWidth: '52px',
            }}>
              [{a.risk.slice(0, 4)}]
            </span>

            <span style={{ color: 'var(--white)', fontFamily: 'var(--font-mono)' }}>
              E-{String(a.engineId).padStart(3, '0')}
            </span>
            <span style={{ color: 'var(--muted)' }}>RUL {a.rul}</span>
            <span style={{ color: 'var(--muted)' }}>cycle {a.cycle}</span>

            {/* Timestamp pushed to the right */}
            <span style={{ color: 'var(--muted)', marginLeft: 'auto' }}>{a.time}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
