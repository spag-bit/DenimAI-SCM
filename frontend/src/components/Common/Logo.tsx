import { Link } from "@tanstack/react-router"

import { cn } from "@/lib/utils"

interface LogoProps {
  variant?: "full" | "icon" | "responsive"
  className?: string
  asLink?: boolean
}

function BrandIcon({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        "flex items-center justify-center rounded-lg bg-primary font-bold text-primary-foreground",
        className,
      )}
    >
      D
    </div>
  )
}

export function Logo({
  variant = "full",
  className,
  asLink = true,
}: LogoProps) {
  const content =
    variant === "responsive" ? (
      <div className={cn("flex items-center gap-2.5", className)}>
        <BrandIcon className="size-9 text-lg group-data-[collapsible=icon]:size-8" />
        <div className="flex flex-col group-data-[collapsible=icon]:hidden">
          <span className="text-sm font-bold leading-tight">Denim AI</span>
          <span className="text-[11px] opacity-60">Supply Chain Manager</span>
        </div>
      </div>
    ) : variant === "icon" ? (
      <BrandIcon className={cn("size-9 text-lg", className)} />
    ) : (
      <div className={cn("flex items-center gap-3", className)}>
        <BrandIcon className="size-10 text-xl" />
        <div className="flex flex-col">
          <span className="text-lg font-bold leading-tight">Denim AI</span>
          <span className="text-xs opacity-60">Supply Chain Manager</span>
        </div>
      </div>
    )

  if (!asLink) {
    return content
  }

  return <Link to="/">{content}</Link>
}
