import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ColumnDef } from "@tanstack/react-table";
import { usePeriodo, periodoIniFim } from "@/contexts/PeriodoContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable, exportCSV } from "@/components/ui/DataTable";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { fmtInt, calcAge, formatCNS, cn } from "@/lib/utils";
import { Pill, TriangleAlert, Stethoscope, Download } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

type Tab = "top" | "polifarmacia" | "prescritor";

export default function Medicamentos() {
  const { ano, quadrimestre } = usePeriodo();
  const { ini, fim } = periodoIniFim(ano, quadrimestre);
  const [tab, setTab] = useState<Tab>("top");
  const [minMeds, setMinMeds] = useState(5);

  const resumo = useQuery({ queryKey: ["med", "resumo", ini, fim], queryFn: () => get<any>(`/medicamentos/resumo?ini=${ini}&fim=${fim}`) });
  const top = useQuery({ queryKey: ["med", "top", ini, fim], queryFn: () => get<any>(`/medicamentos/top?ini=${ini}&fim=${fim}`), enabled: tab === "top" });
  const pol = useQuery({ queryKey: ["med", "pol", ini, fim, minMeds], queryFn: () => get<any>(`/medicamentos/polifarmacia?ini=${ini}&fim=${fim}&min_meds=${minMeds}`), enabled: tab === "polifarmacia" });
  const pre = useQuery({ queryKey: ["med", "pre", ini, fim], queryFn: () => get<any>(`/medicamentos/prescritor?ini=${ini}&fim=${fim}`), enabled: tab === "prescritor" });

  const tabs: { id: Tab; label: string; icon: any }[] = [
    { id: "top",          label: "Mais prescritos", icon: Pill },
    { id: "polifarmacia", label: "Polifarmácia",   icon: TriangleAlert },
    { id: "prescritor",   label: "Prescritores",   icon: Stethoscope },
  ];

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <Pill className="h-6 w-6 text-brand-600" /> Medicamentos
        </h1>
        <p className="text-sm text-slate-500">Prescrições registradas no PEC · {ini} → {fim}</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <Card><CardBody>
          <div className="text-xs text-slate-500">Prescrições</div>
          <div className="text-2xl font-semibold">{fmtInt(resumo.data?.total_prescricoes ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Pacientes atendidos</div>
          <div className="text-2xl font-semibold">{fmtInt(resumo.data?.cidadaos_atendidos ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Uso contínuo</div>
          <div className="text-2xl font-semibold">{fmtInt(resumo.data?.uso_continuo ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Medicamentos distintos</div>
          <div className="text-2xl font-semibold">{fmtInt(resumo.data?.medicamentos_distintos ?? 0)}</div>
        </CardBody></Card>
      </div>

      <div className="inline-flex rounded-lg bg-white border border-slate-200 p-1 gap-1">
        {tabs.map(t => (
          <button key={t.id} onClick={() => setTab(t.id)}
            className={cn("inline-flex items-center gap-2 px-3 py-1.5 text-sm rounded-md",
              tab === t.id ? "bg-brand-600 text-white" : "text-slate-600 hover:bg-slate-100")}>
            <t.icon className="h-4 w-4" /> {t.label}
          </button>
        ))}
      </div>

      {tab === "top" && (
        <Card>
          <CardHeader title={`Top 30 medicamentos mais prescritos`} />
          <CardBody className="p-0">
            <DataTable compact
              columns={[
                { accessorKey: "principio_ativo", header: "Princípio ativo", cell: c => <span className="font-medium">{c.getValue() as string}</span> },
                { accessorKey: "concentracao", header: "Concentração" },
                { accessorKey: "qt_prescricoes", header: "Prescrições", cell: c => fmtInt(c.getValue() as number) },
                { accessorKey: "pacientes", header: "Pacientes", cell: c => fmtInt(c.getValue() as number) },
              ] as ColumnDef<any, any>[]}
              data={top.data?.linhas ?? []} />
          </CardBody>
        </Card>
      )}

      {tab === "polifarmacia" && (
        <Card>
          <CardHeader
            title={`Polifarmácia — pacientes com ${minMeds}+ medicamentos contínuos`}
            subtitle={`${pol.data?.total ?? 0} pacientes · risco de interações medicamentosas`}
            right={
              <div className="flex gap-1">
                {[3, 5, 7, 10].map(n => (
                  <Button key={n} size="sm" variant={minMeds === n ? "primary" : "secondary"} onClick={() => setMinMeds(n)}>≥{n}</Button>
                ))}
                <Button size="sm" variant="secondary" onClick={() => exportCSV(pol.data?.linhas ?? [], `polifarmacia-${ini}-${fim}.csv`)}>
                  <Download className="h-3 w-3"/> CSV
                </Button>
              </div>
            }
          />
          <CardBody className="p-0">
            <DataTable compact
              columns={[
                { accessorKey: "no_cidadao", header: "Paciente",
                  cell: ({ row }) => (
                    <Link to={`/pacientes/${row.original.id}`} className="font-medium hover:text-brand-700 hover:underline">
                      {row.original.no_cidadao || "—"}
                    </Link>
                  )},
                { accessorKey: "dt_nascimento", header: "Idade", cell: c => { const a = calcAge(c.getValue() as string); return a != null ? `${a}a` : "—"; }},
                { accessorKey: "nu_cns", header: "CNS", cell: c => formatCNS(c.getValue() as string) },
                { accessorKey: "telefone", header: "Telefone" },
                { accessorKey: "qt_meds", header: "Qt meds",
                  cell: c => <Badge variant={(c.getValue() as number) >= 8 ? "danger" : "warning"}>{c.getValue() as number}</Badge> },
                { accessorKey: "medicamentos", header: "Lista", cell: c => <span className="text-xs">{(c.getValue() as string)?.slice(0, 120)}...</span> },
                { accessorKey: "no_equipe", header: "Equipe" },
              ] as ColumnDef<any, any>[]}
              data={pol.data?.linhas ?? []} />
          </CardBody>
        </Card>
      )}

      {tab === "prescritor" && (
        <Card>
          <CardHeader title="Ranking de prescritores" />
          <CardBody className="p-0">
            <DataTable compact
              columns={[
                { accessorKey: "no_profissional", header: "Profissional", cell: c => <span className="font-medium">{c.getValue() as string}</span> },
                { accessorKey: "no_cbo", header: "CBO" },
                { accessorKey: "no_unidade_saude", header: "UBS" },
                { accessorKey: "qt_prescricoes", header: "Prescrições", cell: c => fmtInt(c.getValue() as number) },
                { accessorKey: "pacientes", header: "Pacientes", cell: c => fmtInt(c.getValue() as number) },
                { accessorKey: "medicamentos_distintos", header: "Meds distintos", cell: c => fmtInt(c.getValue() as number) },
              ] as ColumnDef<any, any>[]}
              data={pre.data?.linhas ?? []} />
          </CardBody>
        </Card>
      )}
    </div>
  );
}
