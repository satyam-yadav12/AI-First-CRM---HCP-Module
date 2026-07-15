const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Request failed');
  }
  return res.json();
}

export const api = {
  getHcps: () => request('/hcps'),
  getHcp: (id) => request(`/hcps/${id}`),
  getInteractions: (hcpId) => request(`/interactions${hcpId ? `?hcp_id=${hcpId}` : ''}`),
  createInteraction: (data) => request('/interactions', { method: 'POST', body: JSON.stringify(data) }),
  updateInteraction: (id, data) => request(`/interactions/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  chat: (data) => request('/chat', { method: 'POST', body: JSON.stringify(data) }),
  agent: (data) => request('/agent', { method: 'POST', body: JSON.stringify(data) }),
};
