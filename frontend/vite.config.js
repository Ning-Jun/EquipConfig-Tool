import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';
import path from 'path';

const API_TARGET = process.env.FLOORPLAN_API_TARGET || 'http://127.0.0.1:8000';

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  server: {
    port: 5180,
    proxy: {
      '/api': { target: API_TARGET, changeOrigin: true },
      '/uploads': { target: API_TARGET, changeOrigin: true },
    },
  },
});
