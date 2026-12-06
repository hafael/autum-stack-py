import { test, expect } from '@playwright/test'

test.describe('Core User Journey: Register -> Profile & Language -> API Keys -> Login', () => {
  test('registers, updates profile and language, creates and revokes API key, and logs in', async ({ page }) => {
    const suffix = Date.now().toString().slice(-6)
    const username = `e2e_${suffix}`
    const email = `e2e_${suffix}@example.com`
    const password = 'StrongPassword123!'

    // 1. Register
    await page.goto('/register')
    const regInputs = page.locator('form input')
    await regInputs.nth(0).fill(username)
    await regInputs.nth(1).fill(email)
    await regInputs.nth(2).fill(password)
    await page.locator('form button[type="submit"]').click()

    await expect(page).toHaveURL(/\/dashboard/, { timeout: 15000 })

    // 2. Go to Profile & switch language + update full name
    await page.goto('/profile')
    await expect(page.locator('form')).toBeVisible({ timeout: 10000 })

    const languageSelect = page.locator('select').first()
    if (await languageSelect.isVisible()) {
      await languageSelect.selectOption('pt-BR')
    }

    const firstProfileInput = page.locator('form input').first()
    await firstProfileInput.fill(`E2E User ${suffix}`)
    await page.locator('form button[type="submit"]').click()

    // 3. Switch to API Keys tab, create & revoke key
    const apiTabButton = page.getByRole('button', { name: /API/i })
    await apiTabButton.click()

    const keyNameInput = page.getByRole('textbox').first()
    await keyNameInput.fill(`CI Key ${suffix}`)
    await page.getByRole('button', { name: /Generate Key|Gerar Chave|Generar/i }).click()

    // Close created key modal
    const modalConfirmButton = page.locator('.fixed button').last()
    await expect(modalConfirmButton).toBeVisible({ timeout: 10000 })
    await modalConfirmButton.click()

    // Verify key appears in list and revoke it
    await expect(page.getByText(`CI Key ${suffix}`)).toBeVisible()
    const revokeButton = page.locator('button[title]').last()
    await revokeButton.click()

    // Confirm revocation modal (first button is Confirm/Delete, second is Cancel)
    const confirmRevokeButton = page.locator('.fixed button').first()
    await expect(confirmRevokeButton).toBeVisible({ timeout: 5000 })
    await confirmRevokeButton.click()
    await expect(page.getByText(`CI Key ${suffix}`)).not.toBeVisible({ timeout: 10000 })

    // 4. Clear session and login again
    await page.evaluate(() => localStorage.clear())
    await page.goto('/login')
    const loginInputs = page.locator('form input')
    await loginInputs.nth(0).fill(username)
    await loginInputs.nth(1).fill(password)
    await page.locator('form button[type="submit"]').click()

    await expect(page).toHaveURL(/\/dashboard/, { timeout: 15000 })
  })
})
