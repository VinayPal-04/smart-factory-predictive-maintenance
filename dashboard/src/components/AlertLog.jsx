import React, { useEffect, useRef, useState } from 'react';

const RISK_COLOR = { CRITICAL: 'var(--crit)', WARNING: 'var(--warn)' };
const MAX_ALERTS = 50;

/**
 * Timestamped alert log — logs WARNING/CRITICAL transitions and clears an
 * engine's prior alerts when it restarts from cycle 1.
 */
export default function AlertLog({ engines }) {
  const [alerts, setAlerts] = useState([]);
  const seenRef = useRef(new Set());
  const lastCycleRef = useRef(new Map());

  useEffect(() => {
    const restartedKeys = new Set();

    engines.forEach(eng => {
      const subset = eng.subset_id ?? 'FD001';
      const engKey = `${subset}-${eng.engine_id}`;
      const prevCycle = lastCycleRef.current.get(engKey);

      if (prevCycle != null && eng.last_cycle < prevCycle) {
        restartedKeys.add(engKey);
        for (const k of Array.from(seenRef.current)) {
          if (k.startsWith(`${engKey}-`)) {
            seenRef.current.delete(k);
          }
        }
      }
      lastCycleRef.current.set(engKey, eng.last_cycle);
    });

    const newEntries = [];
    engines.forEach(eng => {
      if (eng.risk_level === 'HEALTHY') return;
      const subset = eng.subset_id ?? 'FD001';
      const engKey = `${subset}-${eng.engine_id}`;
      const alertKey = `${engKey}-${eng.last_cycle}`;
      if (seenRef.current.has(alertKey)) return;
      seenRef.current.add(alertKey);

      newEntries.push({
        id: alertKey,
        engKey,
        subsetId: subset,
        engineId: eng.engine_id,
        cycle: eng.last_cycle,
        risk: eng.risk_level,
        rul: Number(eng.predicted_rul).toFixed(1),
        time: new Date().toLocaleTimeString(),
      });
    });

    if (restartedKeys.size > 0 || newEntries.length > 0) {
      setAlerts(prev => {
        const filtered = restartedKeys.size > 0
          ? prev.filter(a => !restartedKeys.has(a.engKey))
          : prev;
        return [...newEntries.reverse(), ...filtered].slice(0, MAX_ALERTS);
      });
    }
  }, [engines]);

  return (
    <div className="card" style={{ marginTop: '16px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
        <p className="label">Alert Log</p>
        <button
          onClick={() => {
            setAlerts([]);
            seenRef.current.clear();
          }}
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

            <span style={{ color: 'var(--muted)', marginLeft: 'auto' }}>{a.time}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
