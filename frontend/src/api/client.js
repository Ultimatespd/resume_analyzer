const API_BASE_URL = 'http://localhost:8000/api'

export async function request(path, options) {
  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, options)
  } catch {
    throw new Error('Could not reach the backend. Is it running on port 8000?')
  }

  const body = await response.json().catch(() => null)
  if (!response.ok) {
    // FastAPI's own validation errors use a list for `detail`, not a message.
    const detail = body?.detail
    throw new Error(
      typeof detail === 'string'
        ? detail
        : `Request failed (${response.status})`,
    )
  }
  return body
}
