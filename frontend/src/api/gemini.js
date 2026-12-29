import { request } from './client.js'

export function pingGemini() {
  return request('/ping-gemini')
}
