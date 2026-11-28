/**
 * Thin fetch wrappers for REST calls to the FastAPI backend.
 * All paths are relative — Vite proxies /api/* to http://localhost:8000.
 */

const BASE = '/api';

/** Generic fetch helper — throws a descriptive error on non-OK responses. */
async function apiFetch(path, opts = {}) {
  const res = await fetch(`${BASE}${path}`, opts);
  if (!res.ok) throw new Error(`API ${res.status}: ${path}`);
  return res.json();
}

/** GET /engines — list of all active engines with their latest status */
export const fetchEngines = () => apiFetch('/engines/');

/** GET /model/info — metadata about the loaded pkl artifact */
export const fetchModelInfo = () => apiFetch('/model/info');

/** GET /health — simple liveness check */
export const fetchHealth = () => apiFetch('/health');
