import React, { useEffect, useState } from 'react';
import Header        from './components/Header.jsx';
import EngineList    from './components/EngineList.jsx';
import OverviewCards from './components/OverviewCards.jsx';
import RulGauge, { DISPLAY_MAX_RUL } from './components/RulGauge.jsx';
import RiskBadge     from './components/RiskBadge.jsx';
import SensorChart   from './components/SensorChart.jsx';
import AlertLog      from './components/AlertLog.jsx';
import { useEngineStream }            from './hooks/useEngineStream.js';
import { fetchEngines, fetchModelInfo } from './api/client.js';

const POLL_INTERVAL = 2000;
const DEFAULT_THRESHOLDS = { CRITICAL: 30, WARNING: 60 };

export default function App() {
  const [subsetId, setSubsetId]     = useState('FD001');
  const [modelInfo, setModelInfo]   = useState(null);
  const [engines, setEngines]       = useState([]);
  const [selectedId, setSelectedId] = useState(null);

  // Load model metadata, required sensors, and thresholds from /model/info
  useEffect(() => {
    let active = true;
    async function loadInfo() {
      try {
        const info = await fetchModelInfo(subsetId);
        if (active) setModelInfo(info);
      } catch {
        // Retry on next manual subset switch or API startup
      }
    }
    loadInfo();
    return () => { active = false; };
  }, [subsetId]);

  // Poll /engines without recreating the interval when selectedId changes
  useEffect(() => {
    let active = true;
    async function refresh() {
      try {
        const data = await fetchEngines(subsetId);
        if (!active) return;
        setEngines(data);
        setSelectedId(prev => {
          if (prev != null && data.some(e => e.engine_id === prev)) return prev;
          return data.length > 0 ? data[0].engine_id : null;
        });
      } catch {
        // API not yet ready — silent retry on next tick
      }
    }

    refresh();
    const timer = setInterval(refresh, POLL_INTERVAL);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [subsetId]);

  const { data: streamFrame, connected } = useEngineStream(selectedId, subsetId);

  const validStreamFrame = (
    streamFrame
    && streamFrame.engine_id === selectedId
    && (streamFrame.subset_id ?? subsetId) === subsetId
  ) ? streamFrame : null;

  const mergedEngines = engines.map(e =>
    e.engine_id === selectedId && validStreamFrame
      ? { ...e, ...validStreamFrame }
      : e
  );

  const selectedEngine = mergedEngines.find(e => e.engine_id === selectedId) ?? null;
  const thresholds = modelInfo?.risk_thresholds ?? DEFAULT_THRESHOLDS;
  const requiredSensors = modelInfo?.required_sensors ?? [];
  const loadedSubsets = modelInfo?.loaded_subsets ?? [subsetId];

  const handleSubsetChange = (nextSubset) => {
    setSelectedId(null);
    setEngines([]);
    setSubsetId(nextSubset);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden' }}>
      <Header
        isLive={connected}
        subsetId={subsetId}
        loadedSubsets={loadedSubsets}
        onSubsetChange={handleSubsetChange}
      />

      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        <EngineList
          engines={mergedEngines}
          selectedId={selectedId}
          onSelect={setSelectedId}
        />

        <main style={{ flex: 1, overflowY: 'auto', padding: '20px 24px' }}>
          <OverviewCards engines={mergedEngines} thresholds={thresholds} />

          {selectedEngine ? (
            <>
              <div style={{ display: 'flex', gap: '12px', marginBottom: '0' }}>
                <RulGauge
                  rul={selectedEngine.predicted_rul}
                  maxRul={DISPLAY_MAX_RUL}
                  thresholds={thresholds}
                />
                <RiskBadge risk={selectedEngine.risk_level} cycle={selectedEngine.last_cycle} />
              </div>

              <SensorChart
                engineKey={`${subsetId}-${selectedId}`}
                latestFrame={validStreamFrame ?? selectedEngine}
                requiredSensors={requiredSensors}
              />
            </>
          ) : (
            <p style={{ color: 'var(--muted)', marginTop: '60px', textAlign: 'center' }}>
              Select an engine from the sidebar.
            </p>
          )}

          <AlertLog engines={mergedEngines} />
        </main>
      </div>
    </div>
  );
}
