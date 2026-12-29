const API_BASE_URL = 'http://localhost:8000/api'

export async function pingGemini() {
  let response
  try {
    response = await fetch(`${API_BASE_URL}/ping-gemini`)
  } catch {
    throw new Error('Could not reach the backend. Is it running on port 8000?')
  }

  const body = await response.json().catch(() => null)
  if (!response.ok) {
    throw new Error(body?.detail ?? `Request failed (${response.status})`)
  }
  return body
}
