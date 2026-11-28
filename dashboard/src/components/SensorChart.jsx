import React, { useRef } from 'react';
import {
  LineChart, Line, XAxis, YAxis,
  Tooltip, CartesianGrid, ResponsiveContainer,
} from 'recharts';

// Sensors to plot — update these to match your actual feature column names
const PLOT_SENSORS = ['sensor_2', 'sensor_3', 'sensor_4', 'sensor_11'];

// Monochrome line shades: white -> light grey -> mid grey -> dark grey
const LINE_COLORS = ['#f0f0f0', '#aaaaaa', '#777777', '#444444'];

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
 * historyRef persists across renders so the chart doesn't reset on re-render.
 *
 * @param {object|null} latestFrame - the latest WebSocket data frame
 * @param {number}      maxPoints   - how many cycles to keep in view
 */
export default function SensorChart({ latestFrame, maxPoints = 60 }) {
  // useRef keeps history without triggering re-renders itself
  const historyRef = useRef([]);

  if (latestFrame?.sensors) {
    const point = { cycle: latestFrame.last_cycle };
    PLOT_SENSORS.forEach(s => { point[s] = latestFrame.sensors[s] ?? null; });

    const last = historyRef.current.at(-1);
    // Only append when cycle actually advanced (avoid duplicates)
    if (!last || last.cycle !== point.cycle) {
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
          {PLOT_SENSORS.map((s, i) => (
            <Line
              key={s}
              type="monotone"
              dataKey={s}
              stroke={LINE_COLORS[i]}
              strokeWidth={1.5}
              dot={false}
              isAnimationActive={false}  // disabled for live streaming performance
            />
          ))}
        </LineChart>
      </ResponsiveContainer>

      {/* Chart legend */}
      <div style={{ display: 'flex', gap: '16px', marginTop: '10px', flexWrap: 'wrap' }}>
        {PLOT_SENSORS.map((s, i) => (
          <span key={s} style={{
            display: 'flex', alignItems: 'center', gap: '5px',
            fontSize: '11px', color: 'var(--muted)',
          }}>
            <span style={{
              width: '12px', height: '2px',
              background: LINE_COLORS[i],
              display: 'inline-block',
            }} />
            {s}
          </span>
        ))}
      </div>
    </div>
  );
}
