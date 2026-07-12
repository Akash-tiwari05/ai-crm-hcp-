// src/api/client.js
// -----------------------------------------------------------------------------
// Thin fetch wrapper for the FastAPI + LangGraph backend (see backend/app).
// Kept as plain functions (no axios dependency) to minimize setup friction.
// -----------------------------------------------------------------------------

const API_BASE =
  import.meta.env.VITE_API_BASE || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const detail = await res.text().catch(() => '');
    throw new Error(`${options.method || 'GET'} ${path} failed: ${res.status} ${detail}`);
  }
  return res.json();
}

export function sendChatMessage(message, knownHcps) {
  return request('/api/interactions/chat', {
    method: 'POST',
    body: JSON.stringify({ message, known_hcps: knownHcps }),
  });
}

export function createStructuredInteraction(payload) {
  return request('/api/interactions', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function editInteraction(interactionId, patch) {
  return request(`/api/interactions/${interactionId}`, {
    method: 'PUT',
    body: JSON.stringify(patch),
  });
}

export function fetchHcps() {
  return request('/api/hcps');
}

export function fetchHcpHistory(hcpId) {
  return request(`/api/hcps/${hcpId}/history`);
}

export function fetchHcpPriority(hcpId) {
  return request(`/api/hcps/${hcpId}/priority`);
}

export function fetchFollowUps() {
  return request('/api/follow-ups');
}

export function runComplianceCheck(text) {
  return request('/api/compliance-check', {
    method: 'POST',
    body: JSON.stringify({ text }),
  });
}