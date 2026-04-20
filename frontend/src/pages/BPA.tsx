import { useState, useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { ColumnDef } from "@tanstack/react-table";
import { api } from "@/lib/api";
import { usePeriodo, periodoIniFim } from "@/contexts/PeriodoContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable, exportCSV } from "@/components/ui/DataTable";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { fmtInt, cn } from "@/lib/utils";
import { Download, Stethoscope, FileSpreadsheet, Building2 } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

type Tab = "profissionais" | "procedimentos" | "unidades";

export default function BPA() {
  const { ano, quadrimestre } = usePeriodo();
  const { ini, fim } = periodoIniFim(ano, quadrimestre);
  const [tab, setTab] = useState<Tab>("profissionais");
  const [busca, setBusca] = useState("");

  const q = useQuery({
    queryKey: ["bpa", tab, ini, fim],
    queryFn: () =>
      tab === "profissionais" ? api.bpaProfissionais(ini, fim) :
      tab === "procedimentos" ? api.bpaProcedimentos(ini, fim) :
                                 api.bpaUnidades(ini, fim),
  });

  const linhas = useMemo(() => {
    const all = q.data?.linhas ?? [];
    if (!busca) return all;
    const qs = busca.toLowerCase();
    return all.filter((l: any) =>
      Object.values(l).some(v => String(v ?? "").toLowerCase().includes(qs))
    );
  }, [q.data, busca]);

  const columns = useMemo<ColumnDef<any, any>[]>(() => {
    if (tab === "profissionais") return [
      { accessorKey: "no_profissional", header: "Profissional", cell: c => <span className="font-medium">{c.getValue() as string}</span> },
      { accessorKey: "no_cbo", header: "CBO" },
      { accessorKey: "no_unidade_saude", header: "UBS" },
      { accessorKey: "qt_atendimentos", header: "Atendimentos", cell: c => fmtInt(c.getValue() as number) },
      { accessorKey: "qt_cidadaos",     header: "Cidadãos",     cell: c => fmtInt(c.getValue() as number) },
    ];
    if (tab === "procedimentos") return [
      { accessorKey: "co_proced", header: "Código" },
      { accessorKey: "ds_proced", header: "Procedimento", cell: c => <span className="font-medium">{c.getValue() as string}</span> },
      { accessorKey: "qt_total",     header: "Total",     cell: c => fmtInt(c.getValue() as number) },
      { accessorKey: "qt_cidadaos",  header: "Cidadãos",  cell: c => fmtInt(c.getValue() as number) },
    ];
    return [
      { accessorKey: "no_unidade_saude", header: "UBS", cell: c => <span className="font-medium">{c.getValue() as string}</span> },
      { accessorKey: "nu_cnes",          header: "CNES" },
      { accessorKey: "fai", header: "FAI", cell: c => fmtInt(c.getValue() as number) },
      { accessorKey: "fao", header: "FAO", cell: c => fmtInt(c.getValue() as number) },
      { accessorKey: "fvd", header: "Visitas", cell: c => fmtInt(c.getValue() as number) },
    ];
  }, [tab]);

  const top10 = linhas.slice(0, 10).map((l: any) => ({
    nome: (l.no_profissional || l.ds_proced || l.no_unidade_saude || "").slice(0, 25),
    valor: l.qt_atendimentos ?? l.qt_total ?? l.fai ?? 0,
  }));

  const tabs: { id: Tab; label: string; icon: any }[] = [
    { id: "profissionais", label: "Profissionais", icon: Stethoscope },
    { id: "procedimentos", label: "Procedimentos", icon: FileSpreadsheet },
    { id: "unidades",      label: "Unidades",      icon: Building2 },
  ];

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold">Produção BPA — {ini} a {fim}</h1>
        <p className="text-sm text-slate-500">Atendimentos, procedimentos e visitas registrados no quadrimestre.</p>
      </div>

      <div className="inline-flex rounded-lg bg-white border border-slate-200 p-1">
        {tabs.map(({ id, label, icon: Icon }) => (
          <button key={id} onClick={() => setTab(id)}
            className={cn("inline-flex items-center gap-2 px-3 py-1.5 text-sm rounded-md transition-colors",
              tab === id ? "bg-brand-600 text-white" : "text-slate-600 hover:bg-slate-100")}>
            <Icon className="h-4 w-4" /> {label}
          </button>
        ))}
      </div>

      <Card>
        <CardHeader title={`TOP 10 — ${tabs.find(t => t.id === tab)!.label}`} />
        <CardBody>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={top10} layout="vertical" margin={{ left: 180 }}>
                <XAxis type="number" />
                <YAxis dataKey="nome" type="category" width={170} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="valor" fill="#1d73f0" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </CardBody>
      </Card>

      <Card>
        <CardHeader title={`${fmtInt(linhas.length)} registros`} right={
          <div className="flex items-center gap-2">
            <Input placeholder="Filtrar..." value={busca} onChange={(e) => setBusca(e.target.value)} className="w-56" />
            <Button variant="secondary" size="sm" onClick={() => exportCSV(linhas, `bpa-${tab}-${ini}-${fim}.csv`)}>
              <Download className="h-3.5 w-3.5" /> CSV
            </Button>
          </div>
        }/>
        <CardBody>
          {q.isLoading
            ? <div className="py-8 text-center text-slate-400">Carregando...</div>
            : <DataTable columns={columns} data={linhas} empty="Sem dados." compact />
          }
        </CardBody>
      </Card>
    </div>
  );
}
