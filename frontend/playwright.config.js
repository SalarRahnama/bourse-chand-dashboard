import { defineConfig } from '@playwright/test'
export default defineConfig({
  testDir: 'tests',
  workers: 1,
  timeout: 45000,
  reporter: 'list',
  use: {
    baseURL: process.env.BOURSE_URL ?? 'http://127.0.0.1:8000',
    channel: process.env.BOURSE_BROWSER ?? 'chrome',
    viewport: { width: 1440, height: 975 },
    reducedMotion: 'reduce',
  },
})
