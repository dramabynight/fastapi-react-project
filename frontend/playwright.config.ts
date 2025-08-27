import type { PlaywrightTestConfig } from '@playwright/test'

const PORT = Number(process.env.PORT || 3000)

const config: PlaywrightTestConfig = {
  testDir: './e2e',
  timeout: 30_000,
  use: {
    baseURL: `http://localhost:${PORT}`,
    headless: true,
  },
  webServer: {
    command: 'bun start',
    port: PORT,
    reuseExistingServer: !process.env.CI,
  },
}

export default config
