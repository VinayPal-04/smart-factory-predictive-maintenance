import React, { useState, useEffect } from 'react';
import Header        from './components/Header.jsx';
import EngineList    from './components/EngineList.jsx';
import OverviewCards from './components/OverviewCards.jsx';
import RulGauge      from './components/RulGauge.jsx';
import RiskBadge     from './components/RiskBadge.jsx';
import SensorChart   from './components/SensorChart.jsx';
import AlertLog      from './components/AlertLog.jsx';
import { useEngineStream } from './hooks/useEngineStream.js';
import { fetchEngines }    from './api/client.js';

const POLL_INTERVAL = 2000; // ms — refresh the engines list every 2 seconds

export default function App() {
  const [engines, setEngines]       = useState([]);
  const [selectedId, setSelectedId] = useState(null);

  // Poll /engines to keep the sidebar in sync with the simulator
  useEffect(() => {
    async function refresh() {
      try {
        const data = await fetchEngines();
        setEngines(data);
        // Auto-select the first engine when the list first arrives
        if (selectedId == null && data.length > 0) {
          setSelectedId(data[0].engine_id);
        }
      } catch {
        // API not yet ready — silent retry on next tick
      }
    }

    refresh();
    const timer = setInterval(refresh, POLL_INTERVAL);
    return () => clearInterval(timer);
  }, [selectedId]);

  // Subscribe to the live WebSocket stream for the selected engine
  const { data: streamFrame, connected } = useEngineStream(selectedId);

  // Merge the latest stream frame into the engines list for the selected engine
  const mergedEngines = engines.map(e =>
    e.engine_id === selectedId && streamFrame
      ? { ...e, ...streamFrame }
      : e
  );

  // The full object for the currently selected engine
  const selectedEngine = mergedEngines.find(e => e.engine_id === selectedId) ?? null;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden' }}>
      <Header isLive={connected} />

      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        {/* Engine selector sidebar */}
        <EngineList
          engines={mergedEngines}
          selectedId={selectedId}
          onSelect={setSelectedId}
        />

        {/* Main content area */}
        <main style={{ flex: 1, overflowY: 'auto', padding: '20px 24px' }}>
          {/* Top stat cards */}
          <OverviewCards engines={mergedEngines} />

          {selectedEngine ? (
            <>
              {/* RUL gauge + risk badge side by side */}
              <div style={{ display: 'flex', gap: '12px', marginBottom: '0' }}>
                <RulGauge rul={selectedEngine.predicted_rul} />
                <RiskBadge risk={selectedEngine.risk_level} cycle={selectedEngine.last_cycle} />
              </div>

              {/* Live streaming sensor chart */}
              <SensorChart latestFrame={streamFrame} />
            </>
          ) : (
            <p style={{ color: 'var(--muted)', marginTop: '60px', textAlign: 'center' }}>
              Select an engine from the sidebar.
            </p>
          )}

          {/* Alert log for all engines */}
          <AlertLog engines={mergedEngines} />
        </main>
      </div>
    </div>
  );
}
