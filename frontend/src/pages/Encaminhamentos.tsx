import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ColumnDef } from "@tanstack/react-table";
import { usePeriodo, periodoIniFim } from "@/contexts/PeriodoContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable, exportCSV } from "@/components/ui/DataTable";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { fmtInt, fmtDate, calcAge, formatCNS, cn } from "@/lib/utils";
import { Share2, Download } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export default function Encaminhamentos() {
  const { ano, quadrimestre } = usePeriodo();
  const { ini, fim } = periodoIniFim(ano, quadrimestre);
  const [esp, setEsp] = useState("");

  const resumo = useQuery({ queryKey: ["enc", "resumo", ini, fim], queryFn: () => get<any>(`/encaminhamentos/resumo?ini=${ini}&fim=${fim}`) });
  const porEsp = useQuery({ queryKey: ["enc", "esp", ini, fim], queryFn: () => get<any>(`/encaminhamentos/por-especialidade?ini=${ini}&fim=${fim}`) });
  const lista = useQuery({ queryKey: ["enc", "lista", ini, fim, esp],
    queryFn: () => {
      const p = new URLSearchParams({ ini, fim });
      if (esp) p.set("especialidade", esp);
      return get<any>(`/encaminhamentos/lista?${p.toString()}`);
    }});

  const top10 = (porEsp.data?.linhas ?? []).slice(0, 10);
  const maxTop = Math.max(...top10.map((x: any) => x.total), 1);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <Share2 className="h-6 w-6 text-violet-600" /> Encaminhamentos
        </h1>
        <p className="text-sm text-slate-500">Referência para especialidades · {ini} → {fim}</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
        <Card><CardBody>
          <div className="text-xs text-slate-500">Total encaminhamentos</div>
          <div className="text-2xl font-semibold">{fmtInt(resumo.data?.total ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Pacientes distintos</div>
          <div className="text-2xl font-semibold">{fmtInt(resumo.data?.cidadaos ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Especialidades</div>
          <div className="text-2xl font-semibold">{fmtInt(resumo.data?.especialidades ?? 0)}</div>
        </CardBody></Card>
      </div>

      <Card>
        <CardHeader title="Top 10 especialidades mais solicitadas" />
        <CardBody>
          <div className="h-64">
            <ResponsiveContainer>
              <BarChart data={top10} layout="vertical" margin={{ left: 220 }}>
                <XAxis type="number" />
                <YAxis dataKey="especialidade" type="category" width={210} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="total" fill="#7c3aed" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-2 flex flex-wrap gap-1">
            {(porEsp.data?.linhas ?? []).map((x: any) => (
              <button key={x.especialidade} onClick={() => setEsp(esp === x.especialidade ? "" : x.especialidade)}
                className={cn("text-xs px-2 py-1 rounded-md border",
                  esp === x.especialidade ? "bg-brand-600 text-white border-brand-600" : "bg-white border-slate-200 hover:bg-slate-50")}>
                {x.especialidade} ({x.total})
              </button>
            ))}
          </div>
        </CardBody>
      </Card>

      <Card>
        <CardHeader
          title={esp ? `Encaminhamentos para "${esp}"` : "Todos os encaminhamentos"}
          subtitle={`${lista.data?.total ?? 0} registros`}
          right={
            <div className="flex gap-2">
              {esp && <Button variant="ghost" size="sm" onClick={() => setEsp("")}>limpar filtro</Button>}
              <Button variant="secondary" size="sm" onClick={() => exportCSV(lista.data?.linhas ?? [], `encaminhamentos-${ini}-${fim}.csv`)}>
                <Download className="h-3 w-3" /> CSV
              </Button>
            </div>
          } />
        <CardBody className="p-0">
          <DataTable compact
            columns={[
              { accessorKey: "no_cidadao", header: "Paciente",
                cell: ({ row }) => <Link to={`/pacientes/${row.original.id}`} className="font-medium hover:text-brand-700 hover:underline">{row.original.no_cidadao || "—"}</Link> },
              { accessorKey: "dt_nascimento", header: "Idade", cell: c => { const a = calcAge(c.getValue() as string); return a != null ? `${a}a` : "—"; }},
              { accessorKey: "especialidade", header: "Especialidade" },
              { accessorKey: "dt_encaminhamento", header: "Data", cell: c => fmtDate(c.getValue() as string) },
              { accessorKey: "dias_espera", header: "Dias atrás",
                cell: c => { const d = c.getValue() as number; return <Badge variant={d > 60 ? "danger" : d > 30 ? "warning" : "neutral"}>{d}d</Badge>; }},
              { accessorKey: "telefone", header: "Telefone" },
              { accessorKey: "nu_cns", header: "CNS", cell: c => formatCNS(c.getValue() as string) },
              { accessorKey: "no_equipe", header: "Equipe" },
              { accessorKey: "no_unidade_saude", header: "UBS" },
            ] as ColumnDef<any, any>[]}
            data={lista.data?.linhas ?? []} />
        </CardBody>
      </Card>
    </div>
  );
}
