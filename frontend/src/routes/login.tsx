import { createFileRoute, redirect } from "@tanstack/react-router"
import { AuthLayout } from "@/components/Common/AuthLayout"
import { LoginForm } from "@/features/auth/components/LoginForm"
import useAuth, { isLoggedIn } from "@/hooks/useAuth"
import { extractErrorMessage } from "@/utils"

export const Route = createFileRoute("/login")({
  component: Login,
  beforeLoad: async () => {
    if (isLoggedIn()) {
      throw redirect({
        to: "/",
      })
    }
  },
  head: () => ({
    meta: [
      {
        title: "Log In - Denim AI Supply Chain Manager",
      },
    ],
  }),
})

function Login() {
  const { loginMutation } = useAuth()

  const errorMessage = loginMutation.error
    ? extractErrorMessage(loginMutation.error as any)
    : null

  return (
    <AuthLayout>
      <LoginForm
        onSubmit={(data) => loginMutation.mutate(data)}
        isPending={loginMutation.isPending}
        error={errorMessage}
      />
    </AuthLayout>
  )
}
