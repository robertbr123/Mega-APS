import { useState, useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ColumnDef } from "@tanstack/react-table";
import { api } from "@/lib/api";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable, exportCSV } from "@/components/ui/DataTable";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Badge } from "@/components/ui/Badge";
import { fmtInt, formatCNS, formatCPF, fmtDate, calcAge, cn } from "@/lib/utils";
import {
  Users, UserCheck, UserX, AlertCircle, Download, Search as SearchIcon,
  ChevronLeft, ChevronRight, ExternalLink, MapPin, Users as UsersIcon,
} from "lucide-react";
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from "recharts";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

type Tab = "resumo" | "duplicidades" | "inconsistencias" | "equipes" | "busca-ativa";

export default function Cadastro() {
  const [tab, setTab] = useState<Tab>("resumo");
  const [meses, setMeses] = useState(12);

  const resumo = useQuery({ queryKey: ["cad", "resumo"], queryFn: api.cadResumo });
  const equipes = useQuery({ queryKey: ["cad", "equipes"], queryFn: api.cadEquipes, enabled: tab === "equipes" });
  const busca = useQuery({ queryKey: ["cad", "busca", meses], queryFn: () => api.cadSemAtendimento(meses, 500), enabled: tab === "busca-ativa" });

  const tabs: { id: Tab; label: string; icon: any }[] = [
    { id: "resumo",          label: "Visão geral", icon: Users },
    { id: "duplicidades",    label: "Duplicidades", icon: AlertCircle },
    { id: "inconsistencias", label: "Inconsistências", icon: AlertCircle },
    { id: "equipes",         label: "Distribuição por equipe", icon: UserCheck },
    { id: "busca-ativa",     label: "Busca ativa",  icon: UserX },
  ];

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Cadastro</h1>

      <div className="inline-flex flex-wrap rounded-lg bg-white border border-slate-200 p-1 gap-1">
        {tabs.map(({ id, label, icon: Icon }) => (
          <button key={id} onClick={() => setTab(id)}
            className={cn("inline-flex items-center gap-2 px-3 py-1.5 text-sm rounded-md transition-colors",
              tab === id ? "bg-brand-600 text-white" : "text-slate-600 hover:bg-slate-100")}>
            <Icon className="h-4 w-4" /> {label}
          </button>
        ))}
      </div>

      {tab === "resumo" && <Resumo data={resumo.data} />}
      {tab === "duplicidades" && <Duplicidades />}
      {tab === "inconsistencias" && <Inconsistencias />}
      {tab === "equipes" && <Equipes data={equipes.data?.linhas ?? []} />}
      {tab === "busca-ativa" && <BuscaAtiva data={busca.data?.linhas ?? []} meses={meses} setMeses={setMeses} />}
    </div>
  );
}


function Inconsistencias() {
  const [buscaInput, setBuscaInput] = useState("");
  const [busca, setBusca] = useState("");
  const [page, setPage] = useState(1);
  const q = useQuery({
    queryKey: ["inconsistencias", busca, page],
    queryFn: () => get<any>(`/cadastro/inconsistencias?busca=${encodeURIComponent(busca)}&page=${page}&page_size=50`),
  });

  const linhas = q.data?.linhas ?? [];
  const contadores = q.data?.contadores ?? {};

  return (
    <div className="space-y-3">
      <Card>
        <CardBody>
          <form className="flex gap-2"
            onSubmit={(e) => { e.preventDefault(); setBusca(buscaInput.trim()); setPage(1); }}>
            <Input value={buscaInput} onChange={(e) => setBuscaInput(e.target.value)}
              placeholder="Buscar por nome, CPF ou CNS..." className="flex-1" />
            <Button type="submit">Buscar</Button>
            {busca && <Button variant="ghost" onClick={() => { setBuscaInput(""); setBusca(""); setPage(1); }}>Limpar</Button>}
          </form>
        </CardBody>
      </Card>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {Object.entries(contadores).map(([tipo, n]) => (
          <Card key={tipo}><CardBody>
            <div className="text-xs text-slate-500">{tipo}</div>
            <div className="text-2xl font-semibold text-rose-600">{fmtInt(n as number)}</div>
          </CardBody></Card>
        ))}
      </div>

      <Card>
        <CardHeader title={`${fmtInt(q.data?.total ?? 0)} cadastros com problema`} />
        <CardBody className="p-0">
          {q.isLoading && <div className="py-6 text-center text-slate-400">Carregando...</div>}
          {!q.isLoading && linhas.length === 0 && (
            <div className="py-8 text-center text-slate-400">
              {busca ? `Nenhuma inconsistência para "${busca}".` : "Nenhuma inconsistência detectada."}
            </div>
          )}
          <ul className="divide-y divide-slate-100">
            {linhas.map((l: any) => (
              <li key={l.id} className="px-4 py-3">
                <div className="flex items-center gap-3">
                  <div className="flex-1 min-w-0">
                    <div className="font-medium">
                      {l.no_cidadao || <em className="text-rose-500">Sem nome</em>}
                      {l.st_faleceu === 1 && <Badge variant="danger" className="ml-2">falecido</Badge>}
                    </div>
                    <div className="text-xs text-slate-500 flex flex-wrap gap-x-3 gap-y-0.5 mt-1">
                      {l.dt_nascimento && <span>nasc. {fmtDate(l.dt_nascimento)}</span>}
                      {l.nu_cpf && <span className="tabular-nums">CPF {formatCPF(l.nu_cpf)}</span>}
                      {l.nu_cns && <span className="tabular-nums">CNS {formatCNS(l.nu_cns)}</span>}
                      {l.no_unidade_saude && <span>{l.no_unidade_saude}</span>}
                      {l.no_equipe && <span>{l.no_equipe}</span>}
                    </div>
                    <div className="mt-1 flex flex-wrap gap-1">
                      {l.problemas.map((p: string, i: number) => (
                        <Badge key={i} variant="danger" className="text-[10px]">{p}</Badge>
                      ))}
                    </div>
                  </div>
                  <Link to={`/pacientes/${l.id}`}
                    className="inline-flex items-center gap-1 text-xs text-brand-700 hover:underline">
                    abrir →
                  </Link>
                </div>
              </li>
            ))}
          </ul>
          {q.data && q.data.total_pages > 1 && (
            <div className="flex justify-between items-center p-3 border-t">
              <div className="text-xs text-slate-500">Página {page} de {q.data.total_pages}</div>
              <div className="flex gap-1">
                <Button size="sm" variant="secondary" disabled={page === 1} onClick={() => setPage(p => p - 1)}>
                  Anterior
                </Button>
                <Button size="sm" variant="secondary" disabled={page >= q.data.total_pages} onClick={() => setPage(p => p + 1)}>
                  Próxima
                </Button>
              </div>
            </div>
          )}
        </CardBody>
      </Card>
    </div>
  );
}

function Resumo({ data }: { data: any }) {
  if (!data) return <div className="text-slate-400">Carregando...</div>;
  const metrics = [
    { label: "Total de cidadãos", value: data.total,       icon: Users,     color: "text-brand-600" },
    { label: "Com CPF",           value: data.com_cpf,     icon: UserCheck, color: "text-emerald-600" },
    { label: "Com CNS",           value: data.com_cns,     icon: UserCheck, color: "text-emerald-600" },
    { label: "Com equipe vinculada", value: data.com_equipe, icon: UserCheck, color: "text-emerald-600" },
    { label: "SEM equipe",        value: data.sem_equipe,  icon: UserX,     color: "text-rose-600" },
    { label: "Falecidos",         value: data.falecidos,   icon: AlertCircle, color: "text-slate-500" },
  ];
  const equipePie = [
    { name: "Com equipe", value: data.com_equipe, fill: "#10b981" },
    { name: "Sem equipe", value: data.sem_equipe, fill: "#f43f5e" },
  ];
  const docPie = [
    { name: "Com CPF+CNS", value: Math.min(data.com_cpf, data.com_cns), fill: "#3391fb" },
    { name: "Só CPF",      value: Math.max(0, data.com_cpf - data.com_cns), fill: "#93c5fd" },
    { name: "Só CNS",      value: Math.max(0, data.com_cns - data.com_cpf), fill: "#bfdbfe" },
    { name: "Sem identificação", value: Math.max(0, data.total - Math.max(data.com_cpf, data.com_cns)), fill: "#cbd5e1" },
  ];

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
        {metrics.map(m => (
          <Card key={m.label}>
            <CardBody className="flex items-center gap-3">
              <m.icon className={cn("h-8 w-8", m.color)} />
              <div>
                <div className="text-xs text-slate-500">{m.label}</div>
                <div className="text-2xl font-semibold">{fmtInt(m.value)}</div>
              </div>
            </CardBody>
          </Card>
        ))}
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <CardHeader title="Vinculação de equipe" />
          <CardBody>
            <div className="h-56">
              <ResponsiveContainer>
                <PieChart>
                  <Pie data={equipePie} dataKey="value" outerRadius={80} label={(e: any) => `${e.name}: ${fmtInt(e.value)}`}>
                    {equipePie.map((e, i) => <Cell key={i} fill={e.fill} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </CardBody>
        </Card>
        <Card>
          <CardHeader title="Documentação" />
          <CardBody>
            <div className="h-56">
              <ResponsiveContainer>
                <PieChart>
                  <Pie data={docPie} dataKey="value" outerRadius={80} label={(e: any) => e.value ? e.name : ""}>
                    {docPie.map((e, i) => <Cell key={i} fill={e.fill} />)}
                  </Pie>
                  <Tooltip /><Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </CardBody>
        </Card>
      </div>
    </div>
  );
}

type TipoDup = "cpf" | "cns" | "nome_dn";

function Duplicidades() {
  const [tipo, setTipo] = useState<TipoDup>("cpf");
  const [buscaInput, setBuscaInput] = useState("");
  const [busca, setBusca] = useState("");
  const [page, setPage] = useState(1);
  const pageSize = 20;

  const q = useQuery({
    queryKey: ["dup", tipo, busca, page],
    queryFn: () => {
      const p = new URLSearchParams({
        tipo, busca, page: String(page), page_size: String(pageSize),
      });
      return get<any>(`/cadastro/duplicidades?${p.toString()}`);
    },
  });

  const tipos: { id: TipoDup; label: string }[] = [
    { id: "cpf",     label: "CPF idêntico" },
    { id: "cns",     label: "CNS idêntico" },
    { id: "nome_dn", label: "Nome + Data de nascimento" },
  ];

  const grupos = q.data?.grupos ?? [];
  const totalPages = q.data?.total_pages ?? 1;

  function exportarTudo() {
    const rows: any[] = [];
    for (const g of grupos) {
      for (const c of g.cidadaos) {
        rows.push({
          chave: g.chave, ocorrencias: g.ocorrencias,
          nome: c.no_cidadao, nome_social: c.no_social_cidadao,
          cpf: c.nu_cpf, cns: c.nu_cns,
          data_nascimento: c.dt_nascimento, sexo: c.ds_sexo,
          ubs: c.no_unidade_saude, cnes: c.nu_cnes,
          equipe: c.no_equipe, ine: c.nu_ine,
          id: c.id,
        });
      }
    }
    exportCSV(rows, `duplicidades-${tipo}.csv`);
  }

  return (
    <div className="space-y-3">
      <Card>
        <CardBody>
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex gap-1 p-1 bg-slate-100 rounded-md">
              {tipos.map(t => (
                <button key={t.id}
                  onClick={() => { setTipo(t.id); setPage(1); }}
                  className={cn("px-3 py-1 rounded text-sm transition-colors",
                    tipo === t.id ? "bg-white shadow text-brand-700 font-medium" : "text-slate-600 hover:text-slate-800")}>
                  {t.label}
                </button>
              ))}
            </div>
            <form className="flex-1 flex gap-2 min-w-[260px]"
              onSubmit={(e) => { e.preventDefault(); setBusca(buscaInput.trim()); setPage(1); }}>
              <div className="relative flex-1">
                <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
                <Input value={buscaInput} onChange={(e) => setBuscaInput(e.target.value)}
                  placeholder="Buscar por nome, CPF ou CNS..." className="pl-9" />
              </div>
              <Button type="submit">Buscar</Button>
              {busca && <Button variant="ghost" onClick={() => { setBuscaInput(""); setBusca(""); setPage(1); }}>Limpar</Button>}
            </form>
            <Button variant="secondary" size="sm" onClick={exportarTudo}>
              <Download className="h-3 w-3" /> CSV
            </Button>
          </div>
        </CardBody>
      </Card>

      {/* Resumo */}
      {q.data && (
        <div className="flex flex-wrap items-center gap-3 px-1 text-sm">
          <Badge variant="danger">
            {fmtInt(q.data.total_grupos)} duplicidades ({fmtInt(q.data.total_cidadaos)} cidadãos afetados)
          </Badge>
          {busca && <Badge variant="info">busca: "{busca}"</Badge>}
          <span className="text-xs text-slate-500">critério: {q.data.rotulo}</span>
        </div>
      )}

      {q.isLoading && <Card><CardBody className="text-center text-slate-400 py-6">Buscando...</CardBody></Card>}

      {!q.isLoading && grupos.length === 0 && (
        <Card><CardBody className="text-center text-slate-400 py-8">
          {busca
            ? <>Nenhuma duplicidade encontrada para "<b>{busca}</b>" em {q.data?.rotulo}. Tente outro critério.</>
            : "Nenhuma duplicidade registrada."}
        </CardBody></Card>
      )}

      {/* Grupos */}
      <div className="space-y-3">
        {grupos.map((g: any) => (
          <GrupoDuplicidade key={g.chave} grupo={g} tipo={tipo} />
        ))}
      </div>

      {/* Paginação */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between mt-2">
          <div className="text-xs text-slate-500">
            Página {page} de {totalPages} · {fmtInt(q.data?.total_grupos ?? 0)} duplicidades
          </div>
          <div className="flex gap-1">
            <Button size="sm" variant="secondary" disabled={page === 1} onClick={() => setPage(1)}>««</Button>
            <Button size="sm" variant="secondary" disabled={page === 1} onClick={() => setPage(p => p - 1)}>
              <ChevronLeft className="h-3 w-3" />
            </Button>
            <span className="text-sm tabular-nums px-2 self-center">{page} / {totalPages}</span>
            <Button size="sm" variant="secondary" disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}>
              <ChevronRight className="h-3 w-3" />
            </Button>
            <Button size="sm" variant="secondary" disabled={page >= totalPages} onClick={() => setPage(totalPages)}>»»</Button>
          </div>
        </div>
      )}
    </div>
  );
}

function GrupoDuplicidade({ grupo, tipo }: { grupo: any; tipo: TipoDup }) {
  const rotuloChave = tipo === "cpf" ? "CPF" : tipo === "cns" ? "CNS" : "Nome+Nasc.";
  const chaveFmt = tipo === "cpf" ? formatCPF(grupo.chave)
                 : tipo === "cns" ? formatCNS(grupo.chave)
                 : grupo.chave.replace("|", " · nasc. ");

  return (
    <Card className="border-l-4 border-l-rose-500">
      <CardBody className="p-0">
        <div className="px-4 py-2 bg-rose-50 border-b border-rose-100 flex items-center gap-3">
          <AlertCircle className="h-4 w-4 text-rose-500" />
          <div className="text-sm">
            <span className="text-xs text-slate-500">{rotuloChave}:</span>{" "}
            <span className="font-mono font-medium">{chaveFmt}</span>
          </div>
          <Badge variant="danger" className="ml-auto">{grupo.ocorrencias} cadastros</Badge>
        </div>
        <ul className="divide-y divide-slate-100">
          {grupo.cidadaos.map((c: any) => {
            const age = calcAge(c.dt_nascimento);
            return (
              <li key={c.id} className="px-4 py-3 hover:bg-slate-50 flex items-center gap-3">
                <div className="flex-1 min-w-0">
                  <div className="flex flex-wrap items-baseline gap-2">
                    <span className="font-medium">
                      {c.no_cidadao || <em className="text-rose-500">Sem nome</em>}
                    </span>
                    {c.no_social_cidadao && <span className="text-xs text-slate-500">({c.no_social_cidadao})</span>}
                    {c.st_faleceu === 1 && <Badge variant="danger">falecido</Badge>}
                    {c.ds_sexo && <Badge variant="neutral">{c.ds_sexo}</Badge>}
                    {age != null && <Badge variant="info">{age}a</Badge>}
                  </div>
                  <div className="text-xs text-slate-500 flex flex-wrap items-center gap-x-3 gap-y-0.5 mt-1">
                    {c.dt_nascimento && <span>nasc. {fmtDate(c.dt_nascimento)}</span>}
                    {c.nu_cpf && <span className="tabular-nums">CPF {formatCPF(c.nu_cpf)}</span>}
                    {c.nu_cns && <span className="tabular-nums">CNS {formatCNS(c.nu_cns)}</span>}
                    {c.no_unidade_saude && <span className="inline-flex items-center gap-0.5"><MapPin className="h-3 w-3"/>{c.no_unidade_saude}</span>}
                    {c.no_equipe && <span className="inline-flex items-center gap-0.5"><UsersIcon className="h-3 w-3"/>{c.no_equipe}</span>}
                    <span className="text-slate-400">id {c.id}</span>
                  </div>
                </div>
                <Link to={`/pacientes/${c.id}`}
                  className="inline-flex items-center gap-1 text-xs text-brand-700 hover:bg-brand-50 px-2 py-1 rounded">
                  abrir <ExternalLink className="h-3 w-3" />
                </Link>
              </li>
            );
          })}
        </ul>
      </CardBody>
    </Card>
  );
}

function Equipes({ data }: { data: any[] }) {
  const cols: ColumnDef<any, any>[] = [
    { accessorKey: "no_equipe", header: "Equipe", cell: (c) => c.getValue() ?? <em className="text-rose-500">sem equipe</em> },
    { accessorKey: "nu_ine", header: "INE" },
    { accessorKey: "qt_cidadaos", header: "Cidadãos", cell: (c) => fmtInt(c.getValue() as number) },
  ];
  return <Card><CardBody className="p-0"><DataTable columns={cols} data={data} compact /></CardBody></Card>;
}

function BuscaAtiva({ data, meses, setMeses }: { data: any[]; meses: number; setMeses: (n: number) => void }) {
  const cols: ColumnDef<any, any>[] = [
    { accessorKey: "no_cidadao", header: "Paciente", cell: (c) => <span className="font-medium">{c.getValue() as string ?? "—"}</span> },
    { accessorKey: "nu_cns", header: "CNS", cell: (c) => formatCNS(c.getValue() as string) },
    { accessorKey: "cpf", header: "CPF", cell: (c) => formatCPF(c.getValue() as string) },
    { accessorKey: "dt_ultimo", header: "Último atendimento", cell: (c) => fmtDate(c.getValue() as string) },
  ];
  return (
    <Card>
      <CardHeader title={`Pacientes sem atendimento há mais de ${meses} meses`} subtitle={`${data.length} pacientes encontrados`}
        right={
          <div className="flex gap-2 items-center">
            {[6, 12, 24, 36].map(m => (
              <Button key={m} variant={meses === m ? "primary" : "secondary"} size="sm" onClick={() => setMeses(m)}>{m}m</Button>
            ))}
            <Button variant="secondary" size="sm" onClick={() => exportCSV(data, `busca-ativa-${meses}m.csv`)}><Download className="h-3 w-3"/>CSV</Button>
          </div>
        } />
      <CardBody className="p-0"><DataTable columns={cols} data={data} compact /></CardBody>
    </Card>
  );
}
