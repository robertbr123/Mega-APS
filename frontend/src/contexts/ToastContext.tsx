import { createContext, useCallback, useContext, useEffect, useState, ReactNode } from "react";
import { CheckCircle2, AlertTriangle, AlertCircle, Info, X } from "lucide-react";
import { cn } from "@/lib/utils";

type ToastKind = "success" | "error" | "warning" | "info";

export type Toast = {
  id: number;
  kind: ToastKind;
  title: string;
  message?: string;
  ttl: number;
};

type Ctx = {
  push: (t: Omit<Toast, "id" | "ttl"> & { ttl?: number }) => void;
  success: (title: string, message?: string) => void;
  error: (title: string, message?: string) => void;
  warning: (title: string, message?: string) => void;
  info: (title: string, message?: string) => void;
};

const ToastContext = createContext<Ctx | null>(null);

let seq = 1;

export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<Toast[]>([]);

  const remove = useCallback((id: number) => {
    setItems((xs) => xs.filter((x) => x.id !== id));
  }, []);

  const push = useCallback((t: Omit<Toast, "id" | "ttl"> & { ttl?: number }) => {
    const id = seq++;
    const ttl = t.ttl ?? (t.kind === "error" ? 6500 : 4000);
    const novo: Toast = { id, ttl, ...t };
    setItems((xs) => [...xs, novo]);
    if (ttl > 0) setTimeout(() => remove(id), ttl);
  }, [remove]);

  const ctx: Ctx = {
    push,
    success: (t, m) => push({ kind: "success", title: t, message: m }),
    error:   (t, m) => push({ kind: "error",   title: t, message: m }),
    warning: (t, m) => push({ kind: "warning", title: t, message: m }),
    info:    (t, m) => push({ kind: "info",    title: t, message: m }),
  };

  return (
    <ToastContext.Provider value={ctx}>
      {children}
      <div className="fixed top-4 right-4 z-[9999] flex flex-col gap-2 w-[360px] max-w-[calc(100vw-2rem)]">
        {items.map((t) => <ToastItem key={t.id} t={t} onClose={() => remove(t.id)} />)}
      </div>
    </ToastContext.Provider>
  );
}

function ToastItem({ t, onClose }: { t: Toast; onClose: () => void }) {
  const [saindo, setSaindo] = useState(false);
  useEffect(() => {
    if (t.ttl > 0) {
      const fade = setTimeout(() => setSaindo(true), t.ttl - 300);
      return () => clearTimeout(fade);
    }
  }, [t.ttl]);

  const estilos: Record<ToastKind, { bg: string; icon: any; ic: string }> = {
    success: { bg: "bg-emerald-50 border-emerald-300 text-emerald-900", icon: CheckCircle2, ic: "text-emerald-500" },
    error:   { bg: "bg-rose-50 border-rose-300 text-rose-900",          icon: AlertCircle,  ic: "text-rose-500"   },
    warning: { bg: "bg-amber-50 border-amber-300 text-amber-900",       icon: AlertTriangle,ic: "text-amber-500"  },
    info:    { bg: "bg-sky-50 border-sky-300 text-sky-900",             icon: Info,         ic: "text-sky-500"    },
  };
  const s = estilos[t.kind];
  const Icon = s.icon;
  return (
    <div className={cn(
      "rounded-lg border shadow-lg p-3 flex items-start gap-2 transition-all",
      s.bg,
      saindo ? "opacity-0 translate-x-4" : "opacity-100",
    )}>
      <Icon className={cn("h-4 w-4 shrink-0 mt-0.5", s.ic)} />
      <div className="flex-1 min-w-0">
        <div className="text-sm font-medium">{t.title}</div>
        {t.message && <div className="text-xs opacity-80 mt-0.5">{t.message}</div>}
      </div>
      <button onClick={onClose} className="shrink-0 opacity-50 hover:opacity-100">
        <X className="h-3.5 w-3.5" />
      </button>
    </div>
  );
}

export function useToast() {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error("useToast fora do ToastProvider");
  return ctx;
}
