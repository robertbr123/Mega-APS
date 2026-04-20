import { useState } from "react";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ColumnDef } from "@tanstack/react-table";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable, exportCSV } from "@/components/ui/DataTable";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Paginacao } from "@/components/ui/Paginacao";
import { fmtInt, fmtPct, calcAge, cn } from "@/lib/utils";
import { HandCoins, AlertTriangle, CheckCircle2, Download } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

type Tab = "resumo" | "gestantes" | "criancas" | "risco";

const PAGE_SIZE = 50;

export default function BolsaFamilia() {
  const [tab, setTab] = useState<Tab>("resumo");
  const [page, setPage] = useState(1);
  const [filtro, setFiltro] = useState<"todos" | "pendentes" | "atingiu">("todos");

  const resumo = useQuery({ queryKey: ["bf", "resumo"], queryFn: () => get<any>("/bf/resumo") });
  const cond = useQuery({ queryKey: ["bf", "cond"], queryFn: () => get<any>("/bf/condicionalidades") });

  const gest = useQuery({
    queryKey: ["bf", "gest", page, filtro],
    queryFn: () => get<any>(`/bf/gestantes?page=${page}&page_size=${PAGE_SIZE}&filtro=${filtro}`),
    enabled: tab === "gestantes",
    placeholderData: keepPreviousData,
  });
  const cri = useQuery({
    queryKey: ["bf", "cri", page, filtro],
    queryFn: () => get<any>(`/bf/criancas?page=${page}&page_size=${PAGE_SIZE}&filtro=${filtro}`),
    enabled: tab === "criancas",
    placeholderData: keepPreviousData,
  });
  const risco = useQuery({
    queryKey: ["bf", "risco", page],
    queryFn: () => get<any>(`/bf/risco?page=${page}&page_size=${PAGE_SIZE}`),
    enabled: tab === "risco",
    placeholderData: keepPreviousData,
  });

  function trocaTab(t: Tab) { setTab(t); setPage(1); setFiltro("todos"); }
  function trocaFiltro(f: "todos" | "pendentes" | "atingiu") { setFiltro(f); setPage(1); }

  const tabs: { id: Tab; label: string }[] = [
    { id: "resumo",    label: "Visão geral" },
    { id: "gestantes", label: "Gestantes BF" },
    { id: "criancas",  label: "Crianças 0-6 BF" },
    { id: "risco",     label: "⚠ Risco de perder benefício" },
  ];

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <HandCoins className="h-6 w-6 text-amber-600" /> Bolsa Família · Condicionalidades
        </h1>
        <p className="text-sm text-slate-500">
          Beneficiários BF cruzados com pré-natal, vacinação e antropometria (condicionalidades obrigatórias).
        </p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <Card><CardBody>
          <div className="text-xs text-slate-500">Beneficiários BF</div>
          <div className="text-2xl font-semibold">{fmtInt(resumo.data?.total_beneficiarios ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Identificados no PEC</div>
          <div className="text-2xl font-semibold">{fmtInt(resumo.data?.identificados_pec ?? 0)}</div>
          <div className="text-[10px] text-slate-400">{fmtPct(resumo.data?.pct_identificados ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Gestantes BF pendentes</div>
          <div className="text-2xl font-semibold text-rose-600">{fmtInt(cond.data?.gestantes?.pendentes ?? 0)}</div>
          <div className="text-[10px] text-slate-400">de {fmtInt(cond.data?.gestantes?.total ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Crianças BF sem vacina</div>
          <div className="text-2xl font-semibold text-rose-600">{fmtInt(cond.data?.criancas_0_6?.sem_vacina ?? 0)}</div>
          <div className="text-[10px] text-slate-400">de {fmtInt(cond.data?.criancas_0_6?.total ?? 0)}</div>
        </CardBody></Card>
      </div>

      <div className="inline-flex flex-wrap rounded-lg bg-white border border-slate-200 p-1 gap-1">
        {tabs.map(t => (
          <button key={t.id} onClick={() => trocaTab(t.id)}
            className={cn("inline-flex items-center gap-2 px-3 py-1.5 text-sm rounded-md",
              tab === t.id ? "bg-brand-600 text-white" : "text-slate-600 hover:bg-slate-100")}>
            {t.label}
          </button>
        ))}
      </div>

      {tab === "resumo" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <Card>
            <CardHeader title="Gestantes · pré-natal" subtitle="Mínimo 6 consultas para manter o BF" />
            <CardBody>
              <div className="flex items-end justify-between gap-4">
                <div><div className="text-xs text-slate-500">Total</div><div className="text-3xl font-semibold">{fmtInt(cond.data?.gestantes?.total ?? 0)}</div></div>
                <div><div className="text-xs text-emerald-600">cumpriram</div><div className="text-2xl font-semibold text-emerald-600">{fmtInt(cond.data?.gestantes?.ok ?? 0)}</div></div>
                <div><div className="text-xs text-rose-600">pendentes</div><div className="text-2xl font-semibold text-rose-600">{fmtInt(cond.data?.gestantes?.pendentes ?? 0)}</div></div>
              </div>
              <Button variant="secondary" size="sm" className="mt-3" onClick={() => trocaTab("gestantes")}>Ver lista →</Button>
            </CardBody>
          </Card>

          <Card>
            <CardHeader title="Crianças 0-6" subtitle="Vacina em dia + antropometria semestral" />
            <CardBody>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-sm">
                <div><div className="text-xs text-slate-500">Total</div><div className="text-2xl font-semibold">{fmtInt(cond.data?.criancas_0_6?.total ?? 0)}</div></div>
                <div><div className="text-xs text-emerald-600">OK</div><div className="text-2xl font-semibold text-emerald-600">{fmtInt(cond.data?.criancas_0_6?.ok ?? 0)}</div></div>
                <div><div className="text-xs text-rose-600">Sem vacina</div><div className="text-2xl font-semibold text-rose-600">{fmtInt(cond.data?.criancas_0_6?.sem_vacina ?? 0)}</div></div>
                <div><div className="text-xs text-amber-600">Sem antrop.</div><div className="text-2xl font-semibold text-amber-600">{fmtInt(cond.data?.criancas_0_6?.sem_antropometria ?? 0)}</div></div>
              </div>
              <Button variant="secondary" size="sm" className="mt-3" onClick={() => trocaTab("criancas")}>Ver lista →</Button>
            </CardBody>
          </Card>

          <Card className="lg:col-span-2 border-l-4 border-l-rose-500 bg-rose-50/30">
            <CardHeader
              title={<span className="flex items-center gap-2 text-rose-700"><AlertTriangle className="h-4 w-4"/> Famílias em risco de perder o benefício</span>}
              subtitle="Pessoas que não cumpriram as condicionalidades"
            />
            <CardBody>
              <div className="text-5xl font-bold text-rose-600">
                {fmtInt((cond.data?.gestantes?.pendentes ?? 0) + Math.max(cond.data?.criancas_0_6?.sem_vacina ?? 0, cond.data?.criancas_0_6?.sem_antropometria ?? 0))}
              </div>
              <div className="text-xs text-slate-600 mt-2 max-w-2xl">
                Cada família pendente tem até o envio do SISAB para regularizar. Clique abaixo para ver a lista completa com telefone, equipe e motivo da pendência.
              </div>
              <Button variant="danger" size="sm" className="mt-3" onClick={() => trocaTab("risco")}>Abrir lista de busca ativa →</Button>
            </CardBody>
          </Card>
        </div>
      )}

      {tab === "gestantes" && (
        <Card>
          <CardHeader
            title={`Gestantes BF · ${fmtInt(gest.data?.total ?? 0)} total`}
            subtitle={`página ${gest.data?.page ?? 1} de ${gest.data?.total_pages ?? 1}`}
            right={
              <div className="flex gap-1">
                {(["todos","pendentes","atingiu"] as const).map(f => (
                  <Button key={f} size="sm" variant={filtro === f ? "primary" : "secondary"} onClick={() => trocaFiltro(f)}>
                    {f === "todos" ? "Todas" : f === "pendentes" ? "⚠ Pendentes" : "✓ OK"}
                  </Button>
                ))}
              </div>
            }
          />
          <CardBody className="p-0">
            <DataTable compact
              columns={[
                { accessorKey: "no_cidadao", header: "Paciente",
                  cell: ({ row }) => <Link to={`/pacientes/${row.original.id}`} className="font-medium hover:underline">{row.original.no_cidadao}</Link> },
                { accessorKey: "dt_inicio", header: "Início gestação" },
                { accessorKey: "qt_consultas", header: "Consultas",
                  cell: c => { const n = c.getValue() as number; return <Badge variant={n >= 6 ? "success" : "warning"}>{n}/6</Badge>; } },
                { accessorKey: "condicionalidade_ok", header: "Status",
                  cell: c => c.getValue() ? <Badge variant="success"><CheckCircle2 className="h-3 w-3"/>OK</Badge> : <Badge variant="danger"><AlertTriangle className="h-3 w-3"/>Pendente</Badge> },
                { accessorKey: "telefone", header: "Telefone" },
                { accessorKey: "no_equipe", header: "Equipe" },
              ] as ColumnDef<any, any>[]}
              data={gest.data?.linhas ?? []} />
            <Paginacao page={gest.data?.page ?? 1} totalPages={gest.data?.total_pages ?? 1}
              total={gest.data?.total ?? 0} pageSize={PAGE_SIZE} onPage={setPage} />
          </CardBody>
        </Card>
      )}

      {tab === "criancas" && (
        <Card>
          <CardHeader
            title={`Crianças 0-6 BF · ${fmtInt(cri.data?.total ?? 0)} total`}
            subtitle={`página ${cri.data?.page ?? 1} de ${cri.data?.total_pages ?? 1}`}
            right={
              <div className="flex gap-1">
                {(["todos","pendentes","atingiu"] as const).map(f => (
                  <Button key={f} size="sm" variant={filtro === f ? "primary" : "secondary"} onClick={() => trocaFiltro(f)}>
                    {f === "todos" ? "Todas" : f === "pendentes" ? "⚠ Pendentes" : "✓ OK"}
                  </Button>
                ))}
              </div>
            }
          />
          <CardBody className="p-0">
            <DataTable compact
              columns={[
                { accessorKey: "no_cidadao", header: "Criança",
                  cell: ({ row }) => <Link to={`/pacientes/${row.original.id}`} className="font-medium hover:underline">{row.original.no_cidadao}</Link> },
                { accessorKey: "dt_nascimento", header: "Idade", cell: c => { const a = calcAge(c.getValue() as string); return a != null ? `${a}a` : "—"; } },
                { accessorKey: "vacina_ok", header: "Vacina",
                  cell: c => c.getValue() === 1 ? <Badge variant="success">OK</Badge> : <Badge variant="danger">atrasada</Badge> },
                { accessorKey: "antropometria_ok", header: "Antropometria 6m",
                  cell: c => c.getValue() ? <Badge variant="success">OK</Badge> : <Badge variant="danger">ausente</Badge> },
                { accessorKey: "condicionalidade_ok", header: "Geral",
                  cell: c => c.getValue() ? <Badge variant="success">OK</Badge> : <Badge variant="warning">pendente</Badge> },
                { accessorKey: "telefone", header: "Telefone" },
                { accessorKey: "no_equipe", header: "Equipe" },
              ] as ColumnDef<any, any>[]}
              data={cri.data?.linhas ?? []} />
            <Paginacao page={cri.data?.page ?? 1} totalPages={cri.data?.total_pages ?? 1}
              total={cri.data?.total ?? 0} pageSize={PAGE_SIZE} onPage={setPage} />
          </CardBody>
        </Card>
      )}

      {tab === "risco" && (
        <Card>
          <CardHeader
            title={`⚠ ${fmtInt(risco.data?.total ?? 0)} em risco de perder o benefício`}
            subtitle={`Condicionalidades não cumpridas · página ${risco.data?.page ?? 1} de ${risco.data?.total_pages ?? 1}`}
            right={<Button variant="secondary" size="sm" onClick={() => exportCSV(risco.data?.linhas ?? [], "bolsa-familia-risco-pg.csv")}>
              <Download className="h-3 w-3"/> CSV (página)</Button>} />
          <CardBody className="p-0">
            <DataTable compact
              columns={[
                { accessorKey: "no_cidadao", header: "Paciente",
                  cell: ({ row }) => <Link to={`/pacientes/${row.original.id}`} className="font-medium hover:underline">{row.original.no_cidadao}</Link> },
                { accessorKey: "tipo", header: "Tipo", cell: c => <Badge variant="warning">{c.getValue() as string}</Badge> },
                { accessorKey: "motivo", header: "Motivo", cell: c => <span className="text-rose-700 text-xs">{c.getValue() as string}</span> },
                { accessorKey: "telefone", header: "Telefone" },
                { accessorKey: "no_equipe", header: "Equipe" },
                { accessorKey: "no_unidade_saude", header: "UBS" },
              ] as ColumnDef<any, any>[]}
              data={risco.data?.linhas ?? []} />
            <Paginacao page={risco.data?.page ?? 1} totalPages={risco.data?.total_pages ?? 1}
              total={risco.data?.total ?? 0} pageSize={PAGE_SIZE} onPage={setPage} />
          </CardBody>
        </Card>
      )}
    </div>
  );
}
