import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Plus, Search, Edit, Trash2, Timer, CheckCircle2, AlertCircle, XCircle, Ban, RotateCcw, Clock } from "lucide-react";

function statusBadge(lic: { status: string; trial: boolean; expira_em: string }) {
  const hoje = new Date().toISOString().slice(0, 10);
  if (lic.status === "aguardando_aprovacao") {
    return <span className="text-xs px-2 py-0.5 rounded bg-amber-100 text-amber-700 inline-flex items-center gap-1"><Clock className="h-3 w-3"/>Aguardando aprovação</span>;
  }
  if (lic.status === "suspensa") {
    return <span className="text-xs px-2 py-0.5 rounded bg-slate-200 text-slate-700 inline-flex items-center gap-1"><XCircle className="h-3 w-3"/>Suspensa</span>;
  }
  if (lic.expira_em < hoje) {
    return <span className="text-xs px-2 py-0.5 rounded bg-rose-100 text-rose-700 inline-flex items-center gap-1"><AlertCircle className="h-3 w-3"/>Expirada</span>;
  }
  if (lic.trial) {
    return <span className="text-xs px-2 py-0.5 rounded bg-brand-100 text-brand-700 inline-flex items-center gap-1"><Timer className="h-3 w-3"/>Trial</span>;
  }
  return <span className="text-xs px-2 py-0.5 rounded bg-emerald-100 text-emerald-700 inline-flex items-center gap-1"><CheckCircle2 className="h-3 w-3"/>Ativa</span>;
}

function diasRestantes(expira: string): number {
  const h = new Date(); h.setHours(0, 0, 0, 0);
  const e = new Date(expira); e.setHours(0, 0, 0, 0);
  return Math.round((e.getTime() - h.getTime()) / 86400000);
}

function isNovo(criada_em: string): boolean {
  return new Date(criada_em) >= new Date(Date.now() - 7 * 24 * 60 * 60 * 1000);
}

export default function Licencas() {
  const qc = useQueryClient();
  const [busca, setBusca] = useState("");
  const [status, setStatus] = useState<string>("");

  const q = useQuery({
    queryKey: ["licencas", busca, status],
    queryFn: () => api.listarLicencas({ busca: busca || undefined, status: status || undefined }),
  });

  const del = useMutation({
    mutationFn: (id: number) => api.excluirLicenca(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["licencas"] }),
  });

  const suspender = useMutation({
    mutationFn: (id: number) => api.suspenderLicenca(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["licencas"] }),
  });

  const reativar = useMutation({
    mutationFn: (id: number) => api.reativarLicenca(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["licencas"] }),
  });

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Licenças</h1>
        <Link to="/licencas/novo"
          className="bg-brand-600 hover:bg-brand-700 text-white px-4 py-2 rounded-md flex items-center gap-2 text-sm font-medium">
          <Plus className="h-4 w-4" /> Nova licença
        </Link>
      </div>

      <div className="bg-white border border-slate-200 rounded-lg p-3 flex items-center gap-2">
        <Search className="h-4 w-4 text-slate-400" />
        <input
          value={busca}
          onChange={e => setBusca(e.target.value)}
          placeholder="Buscar por cidade, IBGE ou cliente..."
          className="flex-1 outline-none text-sm"
        />
        <select value={status} onChange={e => setStatus(e.target.value)}
          className="text-sm border border-slate-200 rounded px-2 py-1">
          <option value="">Todos status</option>
          <option value="ativa">Ativas</option>
          <option value="suspensa">Suspensas</option>
          <option value="aguardando_aprovacao">Aguardando aprovação</option>
        </select>
      </div>

      <div className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <table className="min-w-full text-sm">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs">
            <tr>
              <th className="px-4 py-2 text-left font-semibold text-slate-600">IBGE</th>
              <th className="px-4 py-2 text-left font-semibold text-slate-600">Cidade / Cliente</th>
              <th className="px-4 py-2 text-left font-semibold text-slate-600">Status</th>
              <th className="px-4 py-2 text-left font-semibold text-slate-600">Expira</th>
              <th className="px-4 py-2 text-left font-semibold text-slate-600">Último check</th>
              <th className="px-4 py-2 text-right font-semibold text-slate-600">Ações</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {q.isLoading && (
              <tr><td colSpan={6} className="px-4 py-6 text-center text-slate-400">Carregando...</td></tr>
            )}
            {q.data?.length === 0 && (
              <tr><td colSpan={6} className="px-4 py-6 text-center text-slate-400">Nenhuma licença cadastrada</td></tr>
            )}
            {q.data?.map(lic => {
              const dr = diasRestantes(lic.expira_em);
              return (
                <tr key={lic.id} className="hover:bg-slate-50">
                  <td className="px-4 py-2.5 font-mono text-xs">{lic.ibge}</td>
                  <td className="px-4 py-2.5">
                    <div className="font-medium flex items-center gap-1.5">
                      {lic.cidade}{lic.uf ? `/${lic.uf}` : ""}
                      {isNovo(lic.criada_em) && (
                        <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-violet-100 text-violet-700 font-semibold">NOVO</span>
                      )}
                    </div>
                    <div className="text-xs text-slate-500">{lic.cliente_nome}</div>
                  </td>
                  <td className="px-4 py-2.5">{statusBadge(lic)}</td>
                  <td className="px-4 py-2.5 text-xs">
                    {new Date(lic.expira_em).toLocaleDateString("pt-BR")}
                    <div className={`text-[10px] ${dr < 0 ? "text-rose-600" : dr <= 30 ? "text-amber-600" : "text-slate-500"}`}>
                      {dr < 0 ? `há ${-dr} dia(s)` : `em ${dr} dia(s)`}
                    </div>
                  </td>
                  <td className="px-4 py-2.5 text-xs text-slate-500">
                    {lic.ultimo_check
                      ? new Date(lic.ultimo_check).toLocaleString("pt-BR")
                      : "—"}
                    <div className="text-[10px] text-slate-400">{lic.total_checks} check(s)</div>
                  </td>
                  <td className="px-4 py-2.5 text-right">
                    <div className="inline-flex gap-1">
                      <Link to={`/licencas/${lic.id}`} className="p-1.5 rounded hover:bg-slate-100 text-slate-600" title="Editar">
                        <Edit className="h-4 w-4" />
                      </Link>
                      {lic.status === "ativa" ? (
                        <button
                          onClick={() => confirm(`Suspender licença de ${lic.cidade}? O sistema será bloqueado remotamente.`) && suspender.mutate(lic.id)}
                          className="p-1.5 rounded hover:bg-amber-100 text-amber-600" title="Suspender (bloquear remotamente)">
                          <Ban className="h-4 w-4" />
                        </button>
                      ) : lic.status === "suspensa" ? (
                        <button
                          onClick={() => reativar.mutate(lic.id)}
                          className="p-1.5 rounded hover:bg-emerald-100 text-emerald-600" title="Reativar">
                          <RotateCcw className="h-4 w-4" />
                        </button>
                      ) : lic.status === "aguardando_aprovacao" ? (
                        <button
                          onClick={() => reativar.mutate(lic.id)}
                          className="p-1.5 rounded hover:bg-emerald-100 text-emerald-600" title="Aprovar e ativar licença">
                          <CheckCircle2 className="h-4 w-4" />
                        </button>
                      ) : null}
                      <button
                        onClick={() => confirm(`Excluir licença de ${lic.cidade}?`) && del.mutate(lic.id)}
                        className="p-1.5 rounded hover:bg-rose-100 text-rose-600" title="Excluir">
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
