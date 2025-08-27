import { test, expect } from '@playwright/test'

test('home page renders Hello World', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('heading', { name: /hello world/i, level: 1 })).toBeVisible()
})
