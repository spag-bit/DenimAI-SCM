import { createFileRoute } from "@tanstack/react-router"
import {
  Activity,
  AlertTriangle,
  ArrowDown,
  ArrowUp,
  CheckCircle2,
  Clock,
  Factory,
  Palette,
  TrendingUp,
} from "lucide-react"

import { Badge } from "@/components/ui/badge"
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import useAuth from "@/hooks/useAuth"

export const Route = createFileRoute("/_layout/")({
  component: Dashboard,
  head: () => ({
    meta: [
      {
        title: "Dashboard - Denim AI SCM",
      },
    ],
  }),
})

const kpiCards = [
  {
    title: "Active Batches",
    value: "24",
    change: "+3",
    trend: "up" as const,
    icon: Factory,
    description: "vs last week",
  },
  {
    title: "QC Pass Rate",
    value: "94.2%",
    change: "+1.8%",
    trend: "up" as const,
    icon: CheckCircle2,
    description: "vs last month",
  },
  {
    title: "Avg Delay",
    value: "2.1d",
    change: "-0.5d",
    trend: "down" as const,
    icon: Clock,
    description: "vs last month",
  },
  {
    title: "Color Match",
    value: "97.8%",
    change: "+0.3%",
    trend: "up" as const,
    icon: Palette,
    description: "Delta E < 1.5",
  },
]

const recentActivity = [
  {
    id: 1,
    action: "QC inspection completed",
    detail: "Batch #1247 - Indigo Dark Wash",
    time: "12 min ago",
    status: "pass" as const,
  },
  {
    id: 2,
    action: "Color match validated",
    detail: "Sample S-0892 - Delta E: 0.8",
    time: "34 min ago",
    status: "pass" as const,
  },
  {
    id: 3,
    action: "Delay predicted",
    detail: "Batch #1251 - Est. 1.5 day delay",
    time: "1 hr ago",
    status: "warning" as const,
  },
  {
    id: 4,
    action: "Formula generated",
    detail: "Recipe R-447 - Stone Wash Medium",
    time: "2 hr ago",
    status: "info" as const,
  },
  {
    id: 5,
    action: "Defect detected",
    detail: "Batch #1243 - Slub defect (94% conf)",
    time: "3 hr ago",
    status: "alert" as const,
  },
]

const productionSummary = [
  { line: "Line A", status: "Running", batches: 8, efficiency: "92%" },
  { line: "Line B", status: "Running", batches: 6, efficiency: "88%" },
  { line: "Line C", status: "Maintenance", batches: 0, efficiency: "--" },
  { line: "Line D", status: "Running", batches: 10, efficiency: "95%" },
]

function Dashboard() {
  const { user: currentUser } = useAuth()

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">
          Welcome back, {currentUser?.full_name || currentUser?.email}
        </h1>
        <p className="text-muted-foreground mt-1">
          Here's what's happening across your supply chain today.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {kpiCards.map((kpi) => (
          <Card key={kpi.title}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {kpi.title}
              </CardTitle>
              <kpi.icon className="size-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{kpi.value}</div>
              <p className="text-xs text-muted-foreground mt-1 flex items-center gap-1">
                {kpi.trend === "up" ? (
                  <ArrowUp className="size-3 text-emerald-600" />
                ) : (
                  <ArrowDown className="size-3 text-emerald-600" />
                )}
                <span className="font-medium text-emerald-600">
                  {kpi.change}
                </span>{" "}
                {kpi.description}
              </p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Bottom Row */}
      <div className="grid gap-4 lg:grid-cols-2">
        {/* Recent Activity */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <Activity className="size-4" />
              Recent Activity
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recentActivity.map((item) => (
                <div
                  key={item.id}
                  className="flex items-start gap-3"
                >
                  <div className="mt-0.5">
                    {item.status === "pass" && (
                      <CheckCircle2 className="size-4 text-emerald-600" />
                    )}
                    {item.status === "warning" && (
                      <Clock className="size-4 text-amber-500" />
                    )}
                    {item.status === "info" && (
                      <TrendingUp className="size-4 text-blue-500" />
                    )}
                    {item.status === "alert" && (
                      <AlertTriangle className="size-4 text-red-500" />
                    )}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium leading-tight">
                      {item.action}
                    </p>
                    <p className="text-xs text-muted-foreground mt-0.5 truncate">
                      {item.detail}
                    </p>
                  </div>
                  <span className="text-xs text-muted-foreground whitespace-nowrap">
                    {item.time}
                  </span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Production Lines */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base">
              <Factory className="size-4" />
              Production Lines
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div className="grid grid-cols-4 text-xs font-medium text-muted-foreground uppercase tracking-wider pb-2 border-b">
                <span>Line</span>
                <span>Status</span>
                <span className="text-center">Batches</span>
                <span className="text-right">Efficiency</span>
              </div>
              {productionSummary.map((line) => (
                <div
                  key={line.line}
                  className="grid grid-cols-4 items-center text-sm"
                >
                  <span className="font-medium">{line.line}</span>
                  <span>
                    <Badge
                      variant={
                        line.status === "Running" ? "default" : "secondary"
                      }
                      className={
                        line.status === "Running"
                          ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400"
                          : "bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400"
                      }
                    >
                      {line.status}
                    </Badge>
                  </span>
                  <span className="text-center font-mono">{line.batches}</span>
                  <span className="text-right font-mono">{line.efficiency}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
