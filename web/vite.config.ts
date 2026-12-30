import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    // The lazily loaded map chunk is mostly MapLibre itself.
    chunkSizeWarningLimit: 1100,
  },
})
