import { useEffect, useRef, useState } from 'react';

/**
 * Opens a WebSocket connection for the given engineId.
 * Reconnects automatically on disconnect.
 *
 * @param {number|null} engineId - the engine to subscribe to
 * @returns {{ data: object|null, connected: boolean }}
 */
export function useEngineStream(engineId) {
  const [data, setData]           = useState(null);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef(null);

  useEffect(() => {
    if (engineId == null) return;

    // Guard against stale closures after the component unmounts
    let alive = true;

    function connect() {
      // Direct WS connection — bypasses Vite proxy for simplicity
      const ws = new WebSocket(`ws://localhost:8000/ws/stream/${engineId}`);
      wsRef.current = ws;

      ws.onopen  = () => alive && setConnected(true);
      ws.onclose = () => {
        setConnected(false);
        // Reconnect after 2s if still mounted
        if (alive) setTimeout(connect, 2000);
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

    // Cleanup: close socket and stop reconnect loop on unmount or id change
    return () => {
      alive = false;
      wsRef.current?.close();
    };
  }, [engineId]);

  return { data, connected };
}
