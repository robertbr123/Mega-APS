import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { api } from "@/lib/api";
import { Activity, CheckCircle2, Clock, Plus, Key, Timer, XCircle, Sparkles } from "lucide-react";

export default function Dashboard() {
  const m = useQuery({ queryKey: ["metricas"], queryFn: () => api.metricas() });
  const novos = useQuery({
    queryKey: ["licencas", "", ""],
    queryFn: () => api.listarLicencas(),
    select: (data) => {
      const limite = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString();
      return data.filter(l => l.criada_em >= limite);
    },
  });
  const data = m.data;

  const cards = [
    { label: "Licenças ativas", valor: data?.ativas ?? "—", icon: CheckCircle2, cor: "text-emerald-600 bg-emerald-50" },
    { label: "Expirando em 30 dias", valor: data?.expirando_em_30_dias ?? "—", icon: Clock, cor: "text-amber-600 bg-amber-50" },
    { label: "Expiradas", valor: data?.expiradas ?? "—", icon: XCircle, cor: "text-rose-600 bg-rose-50" },
    { label: "Em trial", valor: data?.trial ?? "—", icon: Timer, cor: "text-brand-600 bg-brand-50" },
    { label: "Total cadastradas", valor: data?.total ?? "—", icon: Key, cor: "text-slate-600 bg-slate-100" },
    { label: "Checks (24h)", valor: data?.checks_24h ?? "—", icon: Activity, cor: "text-indigo-600 bg-indigo-50" },
    { label: "Novos (7 dias)", valor: data?.novos_7dias ?? "—", icon: Sparkles, cor: "text-violet-600 bg-violet-50" },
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

      {/* Municípios novos (últimos 7 dias) */}
      {novos.data && novos.data.length > 0 && (
        <div className="bg-white border border-violet-200 rounded-lg overflow-hidden">
          <div className="px-4 py-3 bg-violet-50 border-b border-violet-200 flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-violet-600" />
            <span className="text-sm font-semibold text-violet-700">Novos munícipios (últimos 7 dias)</span>
          </div>
          <table className="min-w-full text-sm">
            <thead className="bg-slate-50 border-b border-slate-100 text-xs">
              <tr>
                <th className="px-4 py-2 text-left text-slate-500">IBGE</th>
                <th className="px-4 py-2 text-left text-slate-500">Cidade</th>
                <th className="px-4 py-2 text-left text-slate-500">Registrado em</th>
                <th className="px-4 py-2 text-left text-slate-500">Status</th>
                <th className="px-4 py-2 text-right text-slate-500">Ação</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {novos.data.map(lic => (
                <tr key={lic.id} className="hover:bg-slate-50">
                  <td className="px-4 py-2.5 font-mono text-xs">{lic.ibge}</td>
                  <td className="px-4 py-2.5 font-medium">{lic.cidade}{lic.uf ? `/${lic.uf}` : ""}</td>
                  <td className="px-4 py-2.5 text-xs text-slate-500">
                    {new Date(lic.criada_em).toLocaleString("pt-BR")}
                  </td>
                  <td className="px-4 py-2.5">
                    {lic.trial
                      ? <span className="text-xs px-2 py-0.5 rounded bg-brand-100 text-brand-700">Trial</span>
                      : <span className="text-xs px-2 py-0.5 rounded bg-emerald-100 text-emerald-700">Ativa</span>}
                  </td>
                  <td className="px-4 py-2.5 text-right">
                    <Link to={`/licencas/${lic.id}`}
                      className="text-xs text-brand-600 hover:underline font-medium">Gerenciar</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
