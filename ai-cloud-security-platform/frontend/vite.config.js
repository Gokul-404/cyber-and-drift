import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      // Route CTIRA endpoints to CTIRA service
      '/api/v1/ctira': {
        target: 'http://localhost:8001',
        changeOrigin: true,
      },
      // Route all other API endpoints to main backend
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    }
  }
})
