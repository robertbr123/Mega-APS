import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ColumnDef } from "@tanstack/react-table";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable } from "@/components/ui/DataTable";
import { fmtInt, fmtDate, cn } from "@/lib/utils";
import { Home, Users, MapPin } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

type Tab = "resumo" | "acs" | "microareas" | "familias";

export default function Territorio() {
  const [tab, setTab] = useState<Tab>("resumo");
  const resumo = useQuery({ queryKey: ["ter", "resumo"], queryFn: () => get<any>("/territorio/resumo") });
  const acs    = useQuery({ queryKey: ["ter", "acs"],    queryFn: () => get<any>("/territorio/acs"),    enabled: tab === "acs" });
  const micro  = useQuery({ queryKey: ["ter", "micro"],  queryFn: () => get<any>("/territorio/microareas"), enabled: tab === "microareas" });
  const fam    = useQuery({ queryKey: ["ter", "fam"],    queryFn: () => get<any>("/territorio/familias?limite=500"), enabled: tab === "familias" });

  const tabs: { id: Tab; label: string; icon: any }[] = [
    { id: "resumo",    label: "Visão geral", icon: MapPin },
    { id: "acs",       label: "ACS",         icon: Users },
    { id: "microareas", label: "Microáreas", icon: MapPin },
    { id: "familias",  label: "Famílias",    icon: Home },
  ];

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Território</h1>

      <div className="inline-flex rounded-lg bg-white border border-slate-200 p-1 gap-1 flex-wrap">
        {tabs.map(({ id, label, icon: Icon }) => (
          <button key={id} onClick={() => setTab(id)}
            className={cn("inline-flex items-center gap-2 px-3 py-1.5 text-sm rounded-md transition-colors",
              tab === id ? "bg-brand-600 text-white" : "text-slate-600 hover:bg-slate-100")}>
            <Icon className="h-4 w-4" /> {label}
          </button>
        ))}
      </div>

      {tab === "resumo" && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card><CardBody className="flex items-center gap-3">
            <Home className="h-10 w-10 text-brand-600" />
            <div>
              <div className="text-xs text-slate-500">Famílias cadastradas</div>
              <div className="text-3xl font-semibold">{fmtInt(resumo.data?.total_familias)}</div>
            </div>
          </CardBody></Card>
          <Card><CardBody className="flex items-center gap-3">
            <MapPin className="h-10 w-10 text-emerald-600" />
            <div>
              <div className="text-xs text-slate-500">Microáreas ativas</div>
              <div className="text-3xl font-semibold">{fmtInt(resumo.data?.total_microareas)}</div>
            </div>
          </CardBody></Card>
          <Card><CardBody className="flex items-center gap-3">
            <Users className="h-10 w-10 text-violet-600" />
            <div>
              <div className="text-xs text-slate-500">ACS ativos (6m)</div>
              <div className="text-3xl font-semibold">{fmtInt(resumo.data?.total_acs_ativos)}</div>
            </div>
          </CardBody></Card>
        </div>
      )}

      {tab === "acs" && (
        <Card>
          <CardHeader title={`Agentes Comunitários de Saúde — ${acs.data?.total ?? 0}`} />
          <CardBody className="p-0">
            <DataTable compact
              columns={[
                { accessorKey: "acs", header: "Profissional", cell: (c) => <span className="font-medium">{c.getValue() as string}</span> },
                { accessorKey: "no_equipe", header: "Equipe" },
                { accessorKey: "no_unidade_saude", header: "UBS" },
                { accessorKey: "qt_visitas", header: "Visitas (12m)", cell: (c) => fmtInt(c.getValue() as number) },
                { accessorKey: "cidadaos", header: "Pessoas", cell: (c) => fmtInt(c.getValue() as number) },
                { accessorKey: "ultima_visita", header: "Última visita", cell: (c) => fmtDate(c.getValue() as string) },
              ] as ColumnDef<any, any>[]}
              data={acs.data?.linhas ?? []} />
          </CardBody>
        </Card>
      )}

      {tab === "microareas" && (
        <Card>
          <CardHeader title={`Microáreas — ${micro.data?.total ?? 0}`} />
          <CardBody className="p-0">
            <DataTable compact
              columns={[
                { accessorKey: "no_equipe", header: "Equipe" },
                { accessorKey: "nu_ine", header: "INE" },
                { accessorKey: "microarea", header: "Microárea", cell: (c) => <span className="font-mono">{c.getValue() as string}</span> },
                { accessorKey: "cidadaos_visitados", header: "Pessoas", cell: (c) => fmtInt(c.getValue() as number) },
                { accessorKey: "qt_visitas", header: "Visitas", cell: (c) => fmtInt(c.getValue() as number) },
                { accessorKey: "ultima_visita", header: "Última", cell: (c) => fmtDate(c.getValue() as string) },
              ] as ColumnDef<any, any>[]}
              data={micro.data?.linhas ?? []} />
          </CardBody>
        </Card>
      )}

      {tab === "familias" && (
        <Card>
          <CardHeader title={`Famílias — ${fam.data?.total ?? 0}`} />
          <CardBody className="p-0">
            <DataTable compact
              columns={[
                { accessorKey: "prontuario", header: "Prontuário" },
                { accessorKey: "no_logradouro", header: "Endereço", cell: ({ row }) => {
                    const r = row.original as any;
                    return <span>{[r.no_logradouro, r.no_numero, r.no_bairro].filter(Boolean).join(", ") || "—"}</span>;
                }},
                { accessorKey: "no_equipe", header: "Equipe" },
                { accessorKey: "microarea", header: "Microárea" },
                { accessorKey: "integrantes", header: "Pessoas", cell: (c) => fmtInt(c.getValue() as number) },
                { accessorKey: "ultima_atualizacao", header: "Atualizado", cell: (c) => fmtDate(c.getValue() as string) },
              ] as ColumnDef<any, any>[]}
              data={fam.data?.linhas ?? []} />
          </CardBody>
        </Card>
      )}
    </div>
  );
}
