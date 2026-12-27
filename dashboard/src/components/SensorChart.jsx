import React, { useRef } from 'react';
import {
  LineChart, Line, XAxis, YAxis,
  Tooltip, CartesianGrid, ResponsiveContainer,
} from 'recharts';

const DEFAULT_PLOT_SENSORS = ['sensor_02', 'sensor_03', 'sensor_04', 'sensor_11'];
const LINE_COLORS = ['#f0f0f0', '#aaaaaa', '#777777', '#444444'];

function selectPlotSensors(requiredSensors) {
  if (!Array.isArray(requiredSensors) || requiredSensors.length === 0) {
    return DEFAULT_PLOT_SENSORS;
  }
  const preferred = DEFAULT_PLOT_SENSORS.filter(s => requiredSensors.includes(s));
  return preferred.length > 0 ? preferred : requiredSensors.slice(0, 4);
}

/** Minimal tooltip — shows values for the hovered cycle */
function ChartTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div style={{
      background: 'var(--surface)',
      border: '1px solid var(--border)',
      padding: '8px 12px',
      borderRadius: 'var(--radius)',
      fontSize: '12px',
    }}>
      <p style={{ color: 'var(--muted)', marginBottom: '4px' }}>Cycle {label}</p>
      {payload.map(p => (
        <p key={p.dataKey} style={{ color: p.stroke }}>
          {p.dataKey}: {Number(p.value).toFixed(2)}
        </p>
      ))}
    </div>
  );
}

/**
 * Scrolling time-series chart — displays the last `maxPoints` cycles.
 * Clears history when switching engines or when an engine restarts at cycle 1.
 */
export default function SensorChart({
  latestFrame,
  engineKey,
  requiredSensors,
  maxPoints = 60,
}) {
  const historyRef = useRef([]);
  const lastEngineKeyRef = useRef(engineKey);

  if (lastEngineKeyRef.current !== engineKey) {
    historyRef.current = [];
    lastEngineKeyRef.current = engineKey;
  }

  const plotSensors = selectPlotSensors(requiredSensors);

  if (latestFrame?.sensors && latestFrame.last_cycle != null) {
    const point = { cycle: latestFrame.last_cycle };
    plotSensors.forEach(s => { point[s] = latestFrame.sensors[s] ?? null; });

    const last = historyRef.current.at(-1);
    if (last && point.cycle < last.cycle) {
      // Engine restarted (e.g. back to cycle 1) — reset chart history
      historyRef.current = [point];
    } else if (!last || last.cycle !== point.cycle) {
      historyRef.current = [...historyRef.current.slice(-(maxPoints - 1)), point];
    }
  }

  return (
    <div className="card" style={{ marginTop: '16px' }}>
      <p className="label" style={{ marginBottom: '12px' }}>Live Sensor Feed</p>

      <ResponsiveContainer width="100%" height={200}>
        <LineChart data={historyRef.current}>
          <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" />
          <XAxis
            dataKey="cycle"
            stroke="var(--muted)"
            tick={{ fill: 'var(--muted)', fontSize: 11 }}
          />
          <YAxis
            stroke="var(--muted)"
            tick={{ fill: 'var(--muted)', fontSize: 11 }}
            width={55}
          />
          <Tooltip content={<ChartTooltip />} />
          {plotSensors.map((s, i) => (
            <Line
              key={s}
              type="monotone"
              dataKey={s}
              stroke={LINE_COLORS[i % LINE_COLORS.length]}
              strokeWidth={1.5}
              dot={false}
              isAnimationActive={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>

      <div style={{ display: 'flex', gap: '16px', marginTop: '10px', flexWrap: 'wrap' }}>
        {plotSensors.map((s, i) => (
          <span key={s} style={{
            display: 'flex', alignItems: 'center', gap: '5px',
            fontSize: '11px', color: 'var(--muted)',
          }}>
            <span style={{
              width: '12px', height: '2px',
              background: LINE_COLORS[i % LINE_COLORS.length],
              display: 'inline-block',
            }} />
            {s}
          </span>
        ))}
      </div>
    </div>
  );
}
