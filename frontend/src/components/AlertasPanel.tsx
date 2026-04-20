import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { AlertTriangle, AlertCircle, Info, ArrowRight } from "lucide-react";
import { fmtInt, cn } from "@/lib/utils";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

const NIVEIS = {
  critico: { icon: AlertTriangle, cls: "bg-rose-50 border-rose-200 text-rose-800", iconCls: "text-rose-500" },
  alto:    { icon: AlertCircle,   cls: "bg-amber-50 border-amber-200 text-amber-800", iconCls: "text-amber-500" },
  medio:   { icon: Info,          cls: "bg-sky-50 border-sky-200 text-sky-800",       iconCls: "text-sky-500" },
} as const;

export function AlertasPanel() {
  const { data } = useQuery({ queryKey: ["alertas"], queryFn: () => get<{ alertas: any[] }>("/alertas"), staleTime: 5 * 60_000 });
  const alertas = data?.alertas ?? [];

  return (
    <Card>
      <CardHeader title="Alertas da APS" subtitle="Pendências consolidadas para ação imediata" />
      <CardBody className="p-0">
        <ul className="divide-y divide-slate-100">
          {alertas.map((a: any) => {
            const nivel = (NIVEIS as any)[a.nivel] ?? NIVEIS.medio;
            const Icon = nivel.icon;
            return (
              <li key={a.chave} className={cn("px-4 py-3 flex items-center gap-3 border-l-4", nivel.cls)}>
                <Icon className={cn("h-5 w-5 shrink-0", nivel.iconCls)} />
                <div className="flex-1 min-w-0">
                  <div className="font-medium">{a.titulo}</div>
                  <div className="text-xs opacity-80">{a.acao}</div>
                </div>
                <div className="text-2xl font-bold tabular-nums">{fmtInt(a.valor)}</div>
                {a.link && (
                  <Link to={a.link} className="text-xs underline flex items-center gap-1 hover:opacity-70">
                    abrir <ArrowRight className="h-3 w-3" />
                  </Link>
                )}
              </li>
            );
          })}
          {!alertas.length && <li className="p-6 text-center text-slate-400">Sem alertas.</li>}
        </ul>
      </CardBody>
    </Card>
  );
}
