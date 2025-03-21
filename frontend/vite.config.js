import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: '0.0.0.0', // Allow external connections (needed for Docker)
    proxy: {
      '/api': {
        // Use Docker service name 'backend' for container-to-container communication
        // For local development outside Docker, change this to 'http://localhost:8000'
        target: 'http://backend:8000',
        changeOrigin: true,
        secure: false,
      }
    }
  }
})

