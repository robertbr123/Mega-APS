import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { api } from "@/lib/api";
import { Activity, CheckCircle2, Clock, Plus, Key, Timer, XCircle } from "lucide-react";

export default function Dashboard() {
  const m = useQuery({ queryKey: ["metricas"], queryFn: () => api.metricas() });
  const data = m.data;

  const cards = [
    { label: "Licenças ativas", valor: data?.ativas ?? "—", icon: CheckCircle2, cor: "text-emerald-600 bg-emerald-50" },
    { label: "Expirando em 30 dias", valor: data?.expirando_em_30_dias ?? "—", icon: Clock, cor: "text-amber-600 bg-amber-50" },
    { label: "Expiradas", valor: data?.expiradas ?? "—", icon: XCircle, cor: "text-rose-600 bg-rose-50" },
    { label: "Em trial", valor: data?.trial ?? "—", icon: Timer, cor: "text-brand-600 bg-brand-50" },
    { label: "Total cadastradas", valor: data?.total ?? "—", icon: Key, cor: "text-slate-600 bg-slate-100" },
    { label: "Checks (24h)", valor: data?.checks_24h ?? "—", icon: Activity, cor: "text-indigo-600 bg-indigo-50" },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Painel</h1>
        <Link to="/licencas/novo"
          className="bg-brand-600 hover:bg-brand-700 text-white px-4 py-2 rounded-md flex items-center gap-2 text-sm font-medium">
          <Plus className="h-4 w-4" /> Nova licença
        </Link>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {cards.map(c => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="bg-white border border-slate-200 rounded-lg p-5">
              <div className="flex items-center justify-between">
                <div>
                  <div className="text-xs uppercase text-slate-500 tracking-wide">{c.label}</div>
                  <div className="text-3xl font-bold mt-2">{c.valor}</div>
                </div>
                <div className={`h-10 w-10 rounded-lg flex items-center justify-center ${c.cor}`}>
                  <Icon className="h-5 w-5" />
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
