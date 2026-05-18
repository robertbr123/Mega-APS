import { useQuery, keepPreviousData } from "@tanstack/react-query";
import { useParams, useNavigate } from "react-router-dom";
import { useMemo, useState } from "react";
import { api } from "@/lib/api";
import { usePeriodo } from "@/contexts/PeriodoContext";
import { useAuth } from "@/contexts/AuthContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { DataTable, exportCSV } from "@/components/ui/DataTable";
import { fmtDate, fmtInt, fmtPct, calcAge, formatCNS, formatCPF, cn } from "@/lib/utils";
import {
  ArrowLeft, Download, CheckCircle2, AlertTriangle, Phone, MessageCircle,
  Users as UsersIcon, MapPin, Building2, ChevronLeft, ChevronRight, Lock, Printer,
  Clock, XCircle,
} from "lucide-react";
import { HistoricoChart } from "@/components/HistoricoChart";
import { RankingEquipes } from "@/components/RankingEquipes";
import { ColumnDef } from "@tanstack/react-table";

type Linha = {
  id?: number;
  no_cidadao?: string | null;
  nu_cns?: string | null;
  nu_cpf?: string | null;
  telefone?: string | null;
  dt_nascimento?: string | null;
  no_equipe?: string | null;
  nu_ine?: string | null;
  no_unidade_saude?: string | null;
  nu_cnes?: string | null;
  atingiu?: boolean;
  pendencias?: string[] | null;
  [k: string]: any;
};

function whatsappLink(tel?: string | null): string | null {
  if (!tel) return null;
  const n = tel.replace(/\D/g, "");
  if (n.length < 10 || n === "00000000000") return null;
  return `https://wa.me/55${n}`;
}
function telLink(tel?: string | null): string | null {
  if (!tel) return null;
  const n = tel.replace(/\D/g, "");
  if (n.length < 10 || n === "00000000000") return null;
  return `tel:+55${n}`;
}

export default function IndicadorDetalhe() {
  const { codigo = "" } = useParams();
  const { ano, quadrimestre } = usePeriodo();
  const { user } = useAuth();
  const nav = useNavigate();

  const [filtro, setFiltro] = useState("todos");
  const [busca, setBusca] = useState("");
  const [equipe, setEquipe] = useState("");
  const [cnes, setCnes] = useState("");
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(50);

  const resetPag = () => setPage(1);

  const { data: ind } = useQuery({
    queryKey: ["ind", ano, quadrimestre, codigo],
    queryFn: () => api.obterIndicador(codigo, ano, quadrimestre),
  });

  const { data: filtros } = useQuery({
    queryKey: ["ind-filtros", ano, quadrimestre, codigo],
    queryFn: () => api.detalheFiltros(codigo, ano, quadrimestre),
  });

  const { data: det, isLoading, isFetching } = useQuery({
    queryKey: ["ind-detalhe", ano, quadrimestre, codigo, filtro, busca, equipe, cnes, page, pageSize],
    queryFn: () => api.detalheIndicador(codigo, ano, quadrimestre, {
      filtro, q: busca, equipe_ine: equipe, cnes, page, page_size: pageSize,
    }),
    placeholderData: keepPreviousData,
  });

  const scopeDoUser = det?.escopo && (det.escopo.equipe_ine || det.escopo.cnes || det.escopo.microarea);
  const linhas = (det?.linhas ?? []) as Linha[];

  const columns = useMemo<ColumnDef<Linha, any>[]>(() => [
    {
      accessorKey: "no_cidadao",
      header: "Paciente",
      cell: ({ row }) => {
        const r = row.original;
        return (
          <button
            onClick={(e) => { e.stopPropagation(); if (r.id) nav(`/pacientes/${r.id}`); }}
            className="text-left hover:text-brand-700 hover:underline"
            disabled={!r.id}
          >
            <div className="font-medium">{r.no_cidadao || <em className="text-rose-500">Sem nome</em>}</div>
            <div className="text-xs text-slate-500 tabular-nums space-x-2">
              {r.nu_cns && <span>CNS {formatCNS(r.nu_cns)}</span>}
              {r.nu_cpf && <span>CPF {formatCPF(r.nu_cpf)}</span>}
            </div>
          </button>
        );
      },
    },
    {
      accessorKey: "dt_nascimento",
      header: "Idade",
      cell: ({ row }) => {
        const age = calcAge(row.original.dt_nascimento);
        return <div className="text-center tabular-nums">{age != null ? `${age}a` : "—"}</div>;
      },
    },
    {
      accessorKey: "telefone",
      header: "Contato",
      cell: ({ row }) => {
        const tel = row.original.telefone;
        const wa = whatsappLink(tel);
        const t = telLink(tel);
        if (!tel || !t) return <span className="text-slate-400 text-xs">sem contato</span>;
        return (
          <div className="flex items-center gap-1 tabular-nums text-xs">
            <a href={t} onClick={(e) => e.stopPropagation()} className="text-brand-700 hover:underline flex items-center gap-1">
              <Phone className="h-3 w-3" /> {tel}
            </a>
            {wa && (
              <a href={wa} target="_blank" rel="noreferrer" onClick={(e) => e.stopPropagation()}
                 className="text-emerald-600 hover:bg-emerald-50 rounded p-0.5" title="WhatsApp">
                <MessageCircle className="h-3 w-3" />
              </a>
            )}
          </div>
        );
      },
    },
    {
      accessorKey: "no_equipe",
      header: "Equipe / UBS",
      cell: ({ row }) => (
        <div className="text-xs">
          <div className="flex items-center gap-1"><UsersIcon className="h-3 w-3 text-slate-400" />{row.original.no_equipe || "—"}</div>
          <div className="flex items-center gap-1 text-slate-500"><MapPin className="h-3 w-3 text-slate-400" />{row.original.no_unidade_saude || "—"}</div>
        </div>
      ),
    },
    {
      accessorKey: "atingiu",
      header: "Status",
      cell: ({ row }) => {
        const st = (row.original as any).status;
        if (st === "atingiu" || (row.original.atingiu && !st))
          return <Badge variant="success"><CheckCircle2 className="h-3 w-3" /> Atingiu</Badge>;
        if (st === "nao_alcancou")
          return <Badge variant="danger"><XCircle className="h-3 w-3" /> Não alcançou</Badge>;
        if (st === "pendente" || !row.original.atingiu)
          return <Badge variant="warning"><Clock className="h-3 w-3" /> Pendente</Badge>;
        return <Badge variant="neutral">—</Badge>;
      },
    },
    {
      accessorKey: "deadline",
      header: "Prazo",
      cell: ({ row }) => {
        const st = (row.original as any).status;
        const dl = (row.original as any).deadline;
        const dias = (row.original as any).dias_ate_deadline;
        if (!dl) return <span className="text-slate-400 text-xs">—</span>;
        if (st === "atingiu")
          return <span className="text-emerald-600 text-xs">✓ concluído</span>;
        if (st === "nao_alcancou")
          return <span className="text-rose-600 text-xs">encerrado</span>;
        const corDias = dias <= 30 ? "text-rose-600 font-medium" : dias <= 60 ? "text-amber-600" : "text-slate-600";
        return (
          <div className="text-xs">
            <div className="tabular-nums">{fmtDate(dl)}</div>
            <div className={cn("tabular-nums", corDias)}>
              {dias > 0 ? `em ${dias}d` : `venceu há ${-dias}d`}
            </div>
          </div>
        );
      },
    },
    {
      accessorKey: "pendencias",
      header: "O que falta",
      enableSorting: false,
      cell: ({ row }) => {
        const p = row.original.pendencias;
        if (row.original.atingiu) return <span className="text-emerald-600 text-xs">—</span>;
        if (!p || p.length === 0) return <span className="text-slate-400 text-xs">—</span>;
        return (
          <div className="space-y-0.5">
            {p.map((m, i) => (
              <div key={i} className="text-xs text-rose-700 flex items-start gap-1">
                <span className="text-rose-400 select-none">•</span>{m}
              </div>
            ))}
          </div>
        );
      },
    },
  ], [nav]);

  const totalPages = det?.total_pages ?? 1;

  return (
    <div className="space-y-4">
      <button onClick={() => nav(-1)} className="inline-flex items-center gap-1 text-sm text-slate-600 hover:text-brand-600">
        <ArrowLeft className="h-4 w-4" /> Voltar
      </button>

      {/* Indicador header */}
      {ind && (
        <Card>
          <CardBody className="flex items-center gap-6 flex-wrap">
            <div className="flex-1 min-w-[220px]">
              <div className="text-xs font-medium text-slate-500">{ind.codigo}</div>
              <div className="text-xl font-semibold">{ind.nome}</div>
              <div className="text-xs text-slate-400 mt-1">{ind.nota_tecnica}</div>
            </div>
            <div className="flex items-center gap-8 ml-auto flex-wrap">
              <div>
                <div className="text-xs text-slate-500">Valor</div>
                <div className={cn("text-3xl font-semibold", ind.atingiu_meta ? "text-emerald-600" : "text-slate-800")}>
                  {fmtPct(ind.valor)}
                </div>
              </div>
              <div>
                <div className="text-xs text-slate-500">Num / Den</div>
                <div className="text-xl font-medium">{fmtInt(ind.numerador)} / {fmtInt(ind.denominador)}</div>
              </div>
              <div>
                <div className="text-xs text-slate-500">Meta</div>
                <div className="text-xl font-medium">{fmtPct(ind.meta, 0)}</div>
              </div>
            </div>
          </CardBody>
        </Card>
      )}

      {/* Histórico + Ranking lado a lado */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <HistoricoChart codigo={codigo} quadrimestres={6} />
        <RankingEquipes codigo={codigo} ano={ano} quadrimestre={quadrimestre} />
      </div>

      {/* Badge de escopo (se user tem UBS/equipe vinculada) */}
      {scopeDoUser && (
        <div className="bg-brand-50 border border-brand-200 rounded-lg p-3 text-sm flex items-center gap-2 text-brand-900">
          <Lock className="h-4 w-4" />
          <span>
            <b>Seu acesso está limitado</b> ao seu vínculo:
            {det!.escopo.cnes && <> UBS CNES <code className="bg-white px-1 rounded">{det!.escopo.cnes}</code></>}
            {det!.escopo.equipe_ine && <> · Equipe INE <code className="bg-white px-1 rounded">{det!.escopo.equipe_ine}</code></>}
            {det!.escopo.microarea && <> · Microárea {det!.escopo.microarea}</>}
          </span>
        </div>
      )}

      {/* Lista */}
      <Card>
        <CardHeader
          title="Lista nominal · busca ativa"
          subtitle={det ? `${fmtInt(det.total)} pessoas · página ${det.page} de ${det.total_pages}` : "..."}
          right={
            <div className="flex items-center gap-2 flex-wrap">
              {[
                { id: "todos",        label: "Todos",        cor: "secondary" as const },
                { id: "atingiu",      label: "✓ Atingiu",    cor: "success" as const },
                { id: "pendente",     label: "⏱ Pendente",   cor: "warning" as const },
                { id: "nao_alcancou", label: "✗ Não alcançou", cor: "danger" as const },
              ].map((f) => {
                const n = (det as any)?.contadores?.[f.id] as number | undefined;
                return (
                  <Button key={f.id}
                    variant={filtro === f.id ? "primary" : "secondary"} size="sm"
                    onClick={() => { setFiltro(f.id); resetPag(); }}>
                    {f.label}{n !== undefined ? ` (${fmtInt(n)})` : ""}
                  </Button>
                );
              })}
              <Button variant="secondary" size="sm" onClick={() => {
                exportCSV(linhas.map(l => ({
                  ...l,
                  pendencias: Array.isArray(l.pendencias) ? l.pendencias.join(" | ") : l.pendencias,
                  idade: calcAge(l.dt_nascimento) ?? "",
                })), `${codigo}-${ano}Q${quadrimestre}-${filtro}-p${page}.csv`);
              }}>
                <Download className="h-3.5 w-3.5" /> CSV (pg atual)
              </Button>
              <Button variant="secondary" size="sm"
                onClick={async () => {
                  const p = new URLSearchParams({ filtro });
                  if (equipe) p.set("equipe_ine", equipe);
                  if (cnes) p.set("cnes", cnes);
                  const res = await fetch(`/api/pdf/indicador/${codigo}/${ano}/${quadrimestre}?${p.toString()}`);
                  if (!res.ok) return;
                  const blob = await res.blob();
                  const url = URL.createObjectURL(blob);
                  window.open(url, "_blank");
                  setTimeout(() => URL.revokeObjectURL(url), 60_000);
                }}>
                <Printer className="h-3.5 w-3.5" /> PDF
              </Button>
            </div>
          } />
        <CardBody>
          {/* Filtros */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-2 mb-3">
            <Input placeholder="Buscar nome, CNS, CPF, telefone..."
              value={busca} onChange={(e) => { setBusca(e.target.value); resetPag(); }} />

            <select value={equipe}
              onChange={(e) => { setEquipe(e.target.value); resetPag(); }}
              disabled={!!det?.escopo?.equipe_ine}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-sm bg-white disabled:opacity-60">
              <option value="">Todas as equipes ({filtros?.equipes.length ?? 0})</option>
              {filtros?.equipes.map((e) => (
                <option key={e.nu_ine} value={e.nu_ine}>
                  {e.no_equipe} ({e.qt})
                </option>
              ))}
            </select>

            <select value={cnes}
              onChange={(e) => { setCnes(e.target.value); resetPag(); }}
              disabled={!!det?.escopo?.cnes}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-sm bg-white disabled:opacity-60">
              <option value="">Todas as UBS ({filtros?.unidades.length ?? 0})</option>
              {filtros?.unidades.map((u) => (
                <option key={u.nu_cnes} value={u.nu_cnes}>
                  {u.no_unidade_saude} ({u.qt})
                </option>
              ))}
            </select>

            <select value={pageSize} onChange={(e) => { setPageSize(Number(e.target.value)); resetPag(); }}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-sm bg-white">
              <option value={25}>25 por página</option>
              <option value={50}>50 por página</option>
              <option value={100}>100 por página</option>
              <option value={200}>200 por página</option>
            </select>
          </div>

          {/* Filtros ativos */}
          {(equipe || cnes || busca) && (
            <div className="flex flex-wrap items-center gap-2 mb-3 text-xs">
              <span className="text-slate-500">Filtros:</span>
              {busca && <Badge variant="info">busca: "{busca}"</Badge>}
              {equipe && <Badge variant="info"><UsersIcon className="h-3 w-3"/> {filtros?.equipes.find(e => e.nu_ine === equipe)?.no_equipe ?? equipe}</Badge>}
              {cnes && <Badge variant="info"><Building2 className="h-3 w-3"/> {filtros?.unidades.find(u => u.nu_cnes === cnes)?.no_unidade_saude ?? cnes}</Badge>}
              {!scopeDoUser && (
                <button onClick={() => { setBusca(""); setEquipe(""); setCnes(""); resetPag(); }}
                        className="text-rose-600 hover:underline">limpar</button>
              )}
            </div>
          )}

          {/* Tabela */}
          {isLoading
            ? <div className="py-8 text-center text-slate-400">Carregando detalhes...</div>
            : <div className={cn("relative", isFetching && "opacity-60")}>
                <DataTable columns={columns} data={linhas}
                  empty="Sem registros para este filtro." compact
                  virtualRows virtualHeight={540} virtualThreshold={80} />
              </div>
          }

          {/* Paginação */}
          {det && det.total_pages > 1 && (
            <div className="mt-4 flex items-center justify-between">
              <div className="text-xs text-slate-500">
                Mostrando {((page - 1) * pageSize) + 1} – {Math.min(page * pageSize, det.total)} de {fmtInt(det.total)}
              </div>
              <div className="flex items-center gap-1">
                <Button size="sm" variant="secondary" disabled={page === 1} onClick={() => setPage(1)}>««</Button>
                <Button size="sm" variant="secondary" disabled={page === 1} onClick={() => setPage(p => p - 1)}>
                  <ChevronLeft className="h-3 w-3" /> Anterior
                </Button>
                <span className="text-sm tabular-nums px-2">
                  {page} / {totalPages}
                </span>
                <Button size="sm" variant="secondary" disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}>
                  Próxima <ChevronRight className="h-3 w-3" />
                </Button>
                <Button size="sm" variant="secondary" disabled={page >= totalPages} onClick={() => setPage(totalPages)}>»»</Button>
              </div>
            </div>
          )}

          <div className="mt-3 text-xs text-slate-400">
            Clique no nome do paciente para abrir o prontuário. Telefone/WhatsApp clicáveis.
            {user && <span className="ml-2">Logado como <b>{user.full_name}</b> ({user.role})</span>}
          </div>
        </CardBody>
      </Card>
    </div>
  );
}
