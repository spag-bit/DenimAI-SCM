import { Appearance } from "@/components/Common/Appearance"
import { Logo } from "@/components/Common/Logo"
import { Footer } from "./Footer"

interface AuthLayoutProps {
  children: React.ReactNode
}

export function AuthLayout({ children }: AuthLayoutProps) {
  return (
    <div className="grid min-h-svh lg:grid-cols-2">
      <div className="relative hidden bg-[#0f172a] lg:flex lg:flex-col lg:items-center lg:justify-center">
        <div className="flex flex-col items-center gap-4 text-white">
          <div className="flex size-20 items-center justify-center rounded-2xl bg-[#2563eb] text-3xl font-bold">
            D
          </div>
          <div className="text-center">
            <h2 className="text-2xl font-bold tracking-tight">Denim AI</h2>
            <p className="mt-1 text-sm text-slate-400">
              Supply Chain Manager
            </p>
          </div>
        </div>
      </div>
      <div className="flex flex-col gap-4 p-6 md:p-10">
        <div className="flex justify-between items-center lg:justify-end">
          <div className="lg:hidden">
            <Logo variant="full" asLink={false} />
          </div>
          <Appearance />
        </div>
        <div className="flex flex-1 items-center justify-center">
          <div className="w-full max-w-xs">{children}</div>
        </div>
        <Footer />
      </div>
    </div>
  )
}
