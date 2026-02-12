import { expect, test } from "@playwright/test"
import { randomEmail } from "./utils/random"

// Ensure clean state — no stored auth
test.use({ storageState: { cookies: [], origins: [] } })

// Generate a password that meets validation: 8+ chars, uppercase, lowercase, number
const strongPassword = () =>
  `Test${Math.random().toString(36).substring(2, 8)}1A`

test.describe("Full Auth Flow: Register → Login → Logout", () => {
  const email = randomEmail()
  const password = strongPassword()
  const fullName = "Auth Flow Test User"

  test("registers a new account", async ({ page }) => {
    await page.goto("/signup")

    await page.getByTestId("full-name-input").fill(fullName)
    await page.getByTestId("email-input").fill(email)
    await page.getByTestId("password-input").fill(password)
    await page.getByTestId("confirm-password-input").fill(password)
    await page.getByRole("button", { name: "Sign Up" }).click()

    // Should redirect to login after successful registration
    await page.waitForURL("/login")
  })

  test("logs in with the registered account and JWT is stored", async ({
    page,
  }) => {
    await page.goto("/login")

    await page.getByTestId("email-input").fill(email)
    await page.getByTestId("password-input").fill(password)
    await page.getByRole("button", { name: "Log In" }).click()

    await page.waitForURL("/")

    // Verify JWT is stored in localStorage after login
    const accessToken = await page.evaluate(() =>
      localStorage.getItem("access_token"),
    )
    expect(accessToken).toBeTruthy()
    expect(accessToken).not.toBe("")
  })

  test("logs out and JWT is cleared", async ({ page }) => {
    // First log in
    await page.goto("/login")
    await page.getByTestId("email-input").fill(email)
    await page.getByTestId("password-input").fill(password)
    await page.getByRole("button", { name: "Log In" }).click()
    await page.waitForURL("/")

    // Verify JWT exists before logout
    const tokenBefore = await page.evaluate(() =>
      localStorage.getItem("access_token"),
    )
    expect(tokenBefore).toBeTruthy()

    // Perform logout
    await page.getByTestId("user-menu").click()
    await page.getByRole("menuitem", { name: "Log out" }).click()
    await page.waitForURL("/login")

    // Verify JWT is cleared from localStorage after logout
    const tokenAfter = await page.evaluate(() =>
      localStorage.getItem("access_token"),
    )
    expect(tokenAfter).toBeNull()

    const refreshToken = await page.evaluate(() =>
      localStorage.getItem("refresh_token"),
    )
    expect(refreshToken).toBeNull()
  })
})
