import { createFileRoute, redirect } from "@tanstack/react-router"
import { AuthLayout } from "@/components/Common/AuthLayout"
import { RegisterForm } from "@/features/auth/components/RegisterForm"
import useAuth, { isLoggedIn } from "@/hooks/useAuth"

export const Route = createFileRoute("/signup")({
  component: SignUp,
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
        title: "Sign Up - Denim AI Supply Chain Manager",
      },
    ],
  }),
})

function SignUp() {
  const { signUpMutation } = useAuth()

  return (
    <AuthLayout>
      <RegisterForm
        onSubmit={(data) => signUpMutation.mutate(data)}
        isPending={signUpMutation.isPending}
      />
    </AuthLayout>
  )
}

export default SignUp
