const TOKEN_KEY = "preppilot_token";

export function getStoredToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

export async function apiFetch(path, { method = "GET", body = null, isFormData = false } = {}) {
  const headers = {};
  const token = getStoredToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (!isFormData && body !== null) headers["Content-Type"] = "application/json";

  const resp = await fetch(path, {
    method,
    headers,
    body: body === null ? undefined : isFormData ? body : JSON.stringify(body),
  });

  if (resp.status === 204) return null;

  const contentType = resp.headers.get("content-type") || "";
  if (contentType.includes("audio/") || contentType.includes("application/octet-stream")) {
    if (!resp.ok) throw new Error(`Request failed (${resp.status})`);
    return resp.blob();
  }

  let data = null;
  try {
    data = await resp.json();
  } catch {
    data = {};
  }

  if (!resp.ok) {
    const detail = data?.detail || `Request failed (${resp.status})`;
    const err = new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
    err.status = resp.status;
    throw err;
  }
  return data;
}
