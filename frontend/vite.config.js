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
        // The browser sends requests to /api/*, Vite proxy forwards to backend:8000/api/*
        target: 'http://backend:8000',
        changeOrigin: true,
        secure: false,
        rewrite: (path) => path, // Keep /api prefix
      }
    }
  }
})

