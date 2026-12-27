/**
 * Thin fetch wrappers for REST calls to the FastAPI backend.
 * All paths are relative — Vite proxies /api/* to the backend.
 */

const BASE = '/api';

/** Generic fetch helper — throws a descriptive error on non-OK responses. */
async function apiFetch(path, opts = {}) {
  const res = await fetch(`${BASE}${path}`, opts);
  if (!res.ok) throw new Error(`API ${res.status}: ${path}`);
  return res.json();
}

/** GET /engines — list of all active engines with their latest status */
export const fetchEngines = (subsetId) => {
  const q = subsetId ? `?subset_id=${encodeURIComponent(subsetId)}` : '';
  return apiFetch(`/engines/${q}`);
};

/** GET /model/info — metadata, required sensors, and thresholds for a subset */
export const fetchModelInfo = (subsetId) => {
  const q = subsetId ? `?subset_id=${encodeURIComponent(subsetId)}` : '';
  return apiFetch(`/model/info${q}`);
};

/** GET /health — simple liveness check */
export const fetchHealth = () => apiFetch('/health');
