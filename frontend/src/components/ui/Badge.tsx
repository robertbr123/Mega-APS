import { cn } from "@/lib/utils";
import { ReactNode } from "react";

type Variant = "success" | "warning" | "danger" | "neutral" | "info";

export function Badge({ variant = "neutral", children, className }: { variant?: Variant; children: ReactNode; className?: string }) {
  const styles: Record<Variant, string> = {
    success: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
    warning: "bg-amber-50 text-amber-700 ring-amber-600/20",
    danger:  "bg-rose-50 text-rose-700 ring-rose-600/20",
    neutral: "bg-slate-100 text-slate-700 ring-slate-500/20",
    info:    "bg-sky-50 text-sky-700 ring-sky-600/20",
  };
  return (
    <span className={cn("inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium ring-1 ring-inset", styles[variant], className)}>
      {children}
    </span>
  );
}
