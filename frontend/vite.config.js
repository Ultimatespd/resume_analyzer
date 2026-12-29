import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  // The backend's CORS config only allows this port, so fail if it is taken.
  server: { port: 5173, strictPort: true },
})
