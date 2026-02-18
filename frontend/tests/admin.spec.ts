import { expect, test } from "@playwright/test"
import { firstSuperuser, firstSuperuserPassword } from "./config.ts"
import { createUser } from "./utils/privateApi"
import { randomEmail, randomPassword } from "./utils/random"
import { logInUser } from "./utils/user"

test("Admin page is accessible and shows correct title", async ({ page }) => {
  await page.goto("/admin")
  await expect(
    page.getByRole("heading", { name: "User Management" }),
  ).toBeVisible()
  await expect(
    page.getByText("Create, edit, and manage user accounts"),
  ).toBeVisible()
})

test("Add User button is visible", async ({ page }) => {
  await page.goto("/admin")
  await expect(page.getByRole("button", { name: "Add User" })).toBeVisible()
})

test.describe("Admin user management", () => {
  test("Create a new user with role and factory", async ({ page }) => {
    await page.goto("/admin")

    const email = randomEmail()
    const password = randomPassword()
    const fullName = "Test User Admin"

    await page.getByRole("button", { name: "Add User" }).click()

    await page.getByPlaceholder("Email").fill(email)
    await page.getByPlaceholder("Full name").fill(fullName)

    // Select a role from dropdown
    await page.getByText("Select a role").click()
    await page.getByRole("option").first().click()

    // Select a factory
    const factoryCheckbox = page
      .locator('[role="dialog"]')
      .getByRole("checkbox")
      .first()
    if (await factoryCheckbox.isVisible()) {
      await factoryCheckbox.check()
    }

    await page.getByPlaceholder("Password").first().fill(password)
    await page.getByPlaceholder("Confirm password").fill(password)

    await page.getByRole("button", { name: "Create User" }).click()

    await expect(page.getByText("User created successfully")).toBeVisible()
    await expect(page.getByRole("dialog")).not.toBeVisible()
  })

  test("Edit a user successfully", async ({ page }) => {
    await page.goto("/admin")

    // Wait for table to load
    await page.waitForSelector("table")

    // Find a user row with an actions menu
    const firstActionBtn = page
      .getByRole("row")
      .nth(1)
      .getByRole("button")
      .first()
    if (await firstActionBtn.isVisible()) {
      await firstActionBtn.click()
      await page.getByRole("menuitem", { name: "Edit User" }).click()

      await page.getByPlaceholder("Full name").fill("Updated Name E2E")
      await page.getByRole("button", { name: "Save" }).click()

      await expect(page.getByText("User updated successfully")).toBeVisible()
    }
  })

  test("Deactivate a user successfully", async ({ page }) => {
    await page.goto("/admin")

    // Create a user first to deactivate
    const email = randomEmail()
    const password = randomPassword()

    await page.getByRole("button", { name: "Add User" }).click()
    await page.getByPlaceholder("Email").fill(email)
    await page.getByPlaceholder("Full name").fill("Deactivate Me")

    await page.getByText("Select a role").click()
    await page.getByRole("option").first().click()

    const factoryCheckbox = page
      .locator('[role="dialog"]')
      .getByRole("checkbox")
      .first()
    if (await factoryCheckbox.isVisible()) {
      await factoryCheckbox.check()
    }

    await page.getByPlaceholder("Password").first().fill(password)
    await page.getByPlaceholder("Confirm password").fill(password)
    await page.getByRole("button", { name: "Create User" }).click()
    await expect(page.getByText("User created successfully")).toBeVisible()
    await expect(page.getByRole("dialog")).not.toBeVisible()

    // Now deactivate
    const userRow = page.getByRole("row").filter({ hasText: email })
    await userRow.getByRole("button").click()
    await page.getByRole("menuitem", { name: "Deactivate User" }).click()
    await page.getByRole("button", { name: "Deactivate" }).click()

    await expect(
      page.getByText("User deactivated successfully"),
    ).toBeVisible()
  })

  test("Cancel user creation", async ({ page }) => {
    await page.goto("/admin")

    await page.getByRole("button", { name: "Add User" }).click()
    await page.getByPlaceholder("Email").fill("test@example.com")

    await page.getByRole("button", { name: "Cancel" }).click()

    await expect(page.getByRole("dialog")).not.toBeVisible()
  })

  test("Email is required and must be valid", async ({ page }) => {
    await page.goto("/admin")

    await page.getByRole("button", { name: "Add User" }).click()

    await page.getByPlaceholder("Email").fill("invalid-email")
    await page.getByPlaceholder("Email").blur()

    await expect(page.getByText("Invalid email address")).toBeVisible()
  })

  test("Password must be at least 8 characters", async ({ page }) => {
    await page.goto("/admin")

    await page.getByRole("button", { name: "Add User" }).click()

    await page.getByPlaceholder("Email").fill(randomEmail())
    await page.getByPlaceholder("Full name").fill("Test")
    await page.getByPlaceholder("Password").first().fill("short")
    await page.getByPlaceholder("Confirm password").fill("short")
    await page.getByRole("button", { name: "Create User" }).click()

    await expect(
      page.getByText("Password must be at least 8 characters"),
    ).toBeVisible()
  })

  test("Passwords must match", async ({ page }) => {
    await page.goto("/admin")

    await page.getByRole("button", { name: "Add User" }).click()

    await page.getByPlaceholder("Email").fill(randomEmail())
    await page.getByPlaceholder("Password").first().fill(randomPassword())
    await page.getByPlaceholder("Confirm password").fill("different12345")
    await page.getByPlaceholder("Confirm password").blur()

    await expect(page.getByText("Passwords don't match")).toBeVisible()
  })
})

test.describe("Admin page access control", () => {
  test.use({ storageState: { cookies: [], origins: [] } })

  test("Non-admin/non-superuser cannot access admin page", async ({
    page,
  }) => {
    const email = randomEmail()
    const password = randomPassword()

    await createUser({ email, password })
    await logInUser(page, email, password)

    await page.goto("/admin")

    await expect(
      page.getByRole("heading", { name: "User Management" }),
    ).not.toBeVisible()
    await expect(page).not.toHaveURL(/\/admin/)
  })

  test("Superuser can access admin page", async ({ page }) => {
    await logInUser(page, firstSuperuser, firstSuperuserPassword)

    await page.goto("/admin")

    await expect(
      page.getByRole("heading", { name: "User Management" }),
    ).toBeVisible()
  })
})
