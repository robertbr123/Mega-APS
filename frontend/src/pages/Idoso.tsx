import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ColumnDef } from "@tanstack/react-table";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable, exportCSV } from "@/components/ui/DataTable";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { fmtInt, fmtPct, calcAge, formatCNS, cn } from "@/lib/utils";
import { UserCircle, AlertTriangle, Download } from "lucide-react";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from "recharts";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export default function Idoso() {
  const resumo = useQuery({ queryKey: ["idoso", "resumo"], queryFn: () => get<any>("/idoso/resumo") });
  const frag = useQuery({ queryKey: ["idoso", "frag"], queryFn: () => get<any>("/idoso/fragilidade?limite=500") });

  const r = resumo.data || {};
  const dadosIVCF = [
    { name: "Alta vulnerabilidade", value: r.ivcf_alta_vulnerab || 0, fill: "#dc2626" },
    { name: "Moderada", value: r.ivcf_moderada || 0, fill: "#f59e0b" },
    { name: "Baixa", value: r.ivcf_baixa || 0, fill: "#10b981" },
    { name: "Não avaliado", value: Math.max(0, (r.total_idosos_60plus || 0) - (r.ivcf_avaliados || 0)), fill: "#94a3b8" },
  ];

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <UserCircle className="h-6 w-6 text-amber-600" /> Painel do Idoso · IVCF-20
        </h1>
        <p className="text-sm text-slate-500">
          IVCF-20 = Índice de Vulnerabilidade Clínico-Funcional (0 a 40). ≥15 indica alta vulnerabilidade.
        </p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <Card><CardBody>
          <div className="text-xs text-slate-500">Total 60+ anos</div>
          <div className="text-2xl font-semibold">{fmtInt(r.total_idosos_60plus)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">IVCF-20 avaliados</div>
          <div className="text-2xl font-semibold">{fmtInt(r.ivcf_avaliados)}</div>
          <div className="text-[10px] text-slate-400">cobertura {fmtPct(r.pct_cobertura_ivcf)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Alta vulnerabilidade</div>
          <div className="text-2xl font-semibold text-rose-600">{fmtInt(r.ivcf_alta_vulnerab)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">IVCF-20 médio</div>
          <div className="text-2xl font-semibold">{r.ivcf_media ?? "—"}</div>
        </CardBody></Card>
      </div>

      <Card>
        <CardHeader title="Distribuição por vulnerabilidade" />
        <CardBody>
          <div className="h-56">
            <ResponsiveContainer>
              <PieChart>
                <Pie data={dadosIVCF} dataKey="value" outerRadius={80}
                  label={(e: any) => `${e.name}: ${fmtInt(e.value)}`}>
                  {dadosIVCF.map((d, i) => <Cell key={i} fill={d.fill} />)}
                </Pie>
                <Tooltip /><Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </CardBody>
      </Card>

      <Card>
        <CardHeader
          title={<span className="inline-flex items-center gap-2"><AlertTriangle className="h-4 w-4 text-rose-500"/> Idosos frágeis — lista nominal</span>}
          subtitle={`${frag.data?.total ?? 0} idosos com IVCF-20 avaliado, ordenados por risco`}
          right={
            <Button variant="secondary" size="sm"
              onClick={() => exportCSV((frag.data?.linhas ?? []).map((l: any) => ({ ...l, sinais: (l.sinais || []).join(" | ") })), `idosos-fragilidade.csv`)}>
              <Download className="h-3 w-3" /> CSV
            </Button>
          } />
        <CardBody className="p-0">
          <DataTable compact
            columns={[
              { accessorKey: "no_cidadao", header: "Paciente",
                cell: ({ row }) => <Link to={`/pacientes/${row.original.id}`} className="font-medium hover:text-brand-700 hover:underline">{row.original.no_cidadao || "—"}</Link> },
              { accessorKey: "dt_nascimento", header: "Idade", cell: c => { const a = calcAge(c.getValue() as string); return a != null ? `${a}a` : "—"; }},
              { accessorKey: "ivcf", header: "IVCF-20",
                cell: c => {
                  const v = c.getValue() as number;
                  return <Badge variant={v >= 15 ? "danger" : v >= 7 ? "warning" : "success"}>{v}</Badge>;
                }},
              { accessorKey: "classificacao", header: "Classificação" },
              { accessorKey: "sinais", header: "Sinais de alerta",
                cell: c => {
                  const s = (c.getValue() as string[]) || [];
                  return <div className="flex flex-wrap gap-0.5">{s.map((x, i) => <Badge key={i} variant="warning" className="text-[10px]">{x}</Badge>)}</div>;
                }},
              { accessorKey: "telefone", header: "Telefone" },
              { accessorKey: "nu_cns", header: "CNS", cell: c => formatCNS(c.getValue() as string) },
              { accessorKey: "no_equipe", header: "Equipe" },
              { accessorKey: "no_unidade_saude", header: "UBS" },
            ] as ColumnDef<any, any>[]}
            data={frag.data?.linhas ?? []} />
        </CardBody>
      </Card>
    </div>
  );
}
