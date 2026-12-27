import { useEffect, useRef, useState } from 'react';

/**
 * Opens a relative WebSocket connection for the given (subsetId, engineId)
 * through the Vite /ws proxy. Reconnects automatically on disconnect.
 *
 * @param {number|null} engineId
 * @param {string}      subsetId
 * @returns {{ data: object|null, connected: boolean }}
 */
export function useEngineStream(engineId, subsetId = 'FD001') {
  const [data, setData]           = useState(null);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef(null);

  useEffect(() => {
    setData(null);
    setConnected(false);
    if (engineId == null) return;

    let alive = true;
    let reconnectTimer = null;

    function connect() {
      const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const q = subsetId ? `?subset_id=${encodeURIComponent(subsetId)}` : '';
      const ws = new WebSocket(`${proto}//${window.location.host}/ws/stream/${engineId}${q}`);
      wsRef.current = ws;

      ws.onopen = () => {
        if (alive) setConnected(true);
      };
      ws.onclose = () => {
        if (!alive) return;
        setConnected(false);
        reconnectTimer = setTimeout(connect, 2000);
      };
      ws.onmessage = (evt) => {
        if (!alive) return;
        try {
          setData(JSON.parse(evt.data));
        } catch {
          // ignore malformed JSON frames
        }
      };
    }

    connect();

    return () => {
      alive = false;
      if (reconnectTimer) clearTimeout(reconnectTimer);
      wsRef.current?.close();
    };
  }, [engineId, subsetId]);

  return { data, connected };
}
