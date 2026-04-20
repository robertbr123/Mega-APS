import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ColumnDef } from "@tanstack/react-table";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { DataTable, exportCSV } from "@/components/ui/DataTable";
import { fmtDate, fmtInt, calcAge, formatCNS, cn } from "@/lib/utils";
import { Baby, HeartPulse, Activity, Syringe, Printer, Download, ExternalLink, Clock } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

async function baixarPdf(tipo: string) {
  const r = await fetch(`/api/pdf/recall/${tipo}`);
  if (!r.ok) return;
  const blob = await r.blob();
  const url = URL.createObjectURL(blob);
  window.open(url, "_blank");
  setTimeout(() => URL.revokeObjectURL(url), 60_000);
}

type TipoRecall = "criancas-12m" | "gestantes-urgente" | "has-vencer" | "dm-vencer";

const RECALLS = [
  { id: "criancas-12m" as TipoRecall,   label: "Crianças 12 meses",        icon: Syringe,     descricao: "Completam 12 meses em breve e sem vacinação em dia" },
  { id: "gestantes-urgente" as TipoRecall, label: "Gestantes sem pré-natal", icon: Baby,        descricao: "Gestantes com IG ≤ 16 semanas sem 1ª consulta" },
  { id: "has-vencer" as TipoRecall,     label: "HAS a vencer",             icon: HeartPulse,  descricao: "Hipertensos com consulta prestes a completar 6 meses" },
  { id: "dm-vencer" as TipoRecall,      label: "DM / HbA1c a vencer",      icon: Activity,    descricao: "Diabéticos com HbA1c prestes a completar 6 meses" },
];

export default function Recalls() {
  const [tipo, setTipo] = useState<TipoRecall>("criancas-12m");

  const resumo = useQuery({ queryKey: ["recalls", "resumo"], queryFn: () => get<any>("/recalls") });
  const lista = useQuery({
    queryKey: ["recalls", tipo],
    queryFn: () => get<any>(`/recalls/${tipo}`),
  });

  const colsComuns: ColumnDef<any, any>[] = [
    { accessorKey: "no_cidadao", header: "Paciente",
      cell: ({ row }) => (
        <Link to={`/pacientes/${row.original.id}`} className="font-medium hover:text-brand-700 hover:underline">
          {row.original.no_cidadao || "—"}
        </Link>
      )},
    { accessorKey: "dt_nascimento", header: "Idade", cell: (c) => {
      const a = calcAge(c.getValue() as string); return a != null ? `${a}a` : "—";
    }},
    { accessorKey: "nu_cns", header: "CNS", cell: (c) => formatCNS(c.getValue() as string) },
    { accessorKey: "telefone", header: "Telefone" },
    { accessorKey: "no_equipe", header: "Equipe" },
    { accessorKey: "no_unidade_saude", header: "UBS" },
  ];

  const colsEspecificas: Record<TipoRecall, ColumnDef<any, any>[]> = {
    "criancas-12m": [
      { accessorKey: "dt_alvo", header: "Faz 12 meses", cell: (c) => fmtDate(c.getValue() as string) },
      { accessorKey: "dias_ate_alvo", header: "Dias restantes",
        cell: (c) => <Badge variant={(c.getValue() as number) <= 7 ? "danger" : "warning"}>{fmtInt(c.getValue() as number)} dias</Badge> },
    ],
    "gestantes-urgente": [
      { accessorKey: "dt_inicio_gestacao", header: "Início gestação", cell: (c) => fmtDate(c.getValue() as string) },
      { accessorKey: "semanas_atual", header: "Semanas",
        cell: (c) => <Badge variant={(c.getValue() as number) > 12 ? "danger" : "warning"}>{c.getValue() as number} sem</Badge> },
    ],
    "has-vencer": [
      { accessorKey: "dt_ultima", header: "Última consulta", cell: (c) => fmtDate(c.getValue() as string) },
      { accessorKey: "dias_ate_vencer", header: "Vence em",
        cell: (c) => <Badge variant={(c.getValue() as number) <= 7 ? "danger" : "warning"}>{fmtInt(c.getValue() as number)} dias</Badge> },
    ],
    "dm-vencer": [
      { accessorKey: "dt_exame", header: "Última HbA1c", cell: (c) => fmtDate(c.getValue() as string) },
      { accessorKey: "dias_ate_vencer", header: "Vence em",
        cell: (c) => <Badge variant={(c.getValue() as number) <= 7 ? "danger" : "warning"}>{fmtInt(c.getValue() as number)} dias</Badge> },
    ],
  };

  const cols = [...colsComuns.slice(0, 2), ...colsEspecificas[tipo], ...colsComuns.slice(2)];
  const linhas = lista.data?.linhas ?? [];

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <Clock className="h-6 w-6 text-brand-600" /> Recalls · Busca ativa preventiva
        </h1>
        <p className="text-sm text-slate-500">
          Pacientes que vão cair em pendência nos próximos dias. Aja agora para evitar.
        </p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {RECALLS.map(r => {
          const n = resumo.data?.[{
            "criancas-12m": "criancas_12m",
            "gestantes-urgente": "gestantes_sem_prenatal",
            "has-vencer": "has_vencer",
            "dm-vencer": "dm_hba1c_vencer",
          }[r.id] as string];
          const ativo = tipo === r.id;
          return (
            <Card key={r.id}>
              <button onClick={() => setTipo(r.id)} className={cn(
                "w-full text-left block transition-colors",
                ativo ? "bg-brand-50" : "hover:bg-slate-50"
              )}>
                <CardBody className="flex items-start gap-3">
                  <r.icon className={cn("h-8 w-8", ativo ? "text-brand-600" : "text-slate-500")} />
                  <div className="flex-1 min-w-0">
                    <div className="text-xs text-slate-500">{r.label}</div>
                    <div className="text-2xl font-semibold tabular-nums">{fmtInt(n ?? 0)}</div>
                    <div className="text-[10px] text-slate-400 mt-1 line-clamp-2">{r.descricao}</div>
                  </div>
                </CardBody>
              </button>
            </Card>
          );
        })}
      </div>

      <Card>
        <CardHeader
          title={RECALLS.find(r => r.id === tipo)?.label}
          subtitle={`${lista.data?.total ?? 0} pacientes · ${RECALLS.find(r => r.id === tipo)?.descricao}`}
          right={
            <div className="flex gap-2">
              <Button variant="secondary" size="sm" onClick={() => exportCSV(linhas, `recall-${tipo}.csv`)}>
                <Download className="h-3 w-3" /> CSV
              </Button>
              <Button variant="primary" size="sm" onClick={() => baixarPdf(tipo)}>
                <Printer className="h-3 w-3" /> PDF para ACS
              </Button>
            </div>
          }
        />
        <CardBody className="p-0">
          {lista.isLoading
            ? <div className="py-8 text-center text-slate-400">Carregando...</div>
            : <DataTable columns={cols} data={linhas} compact empty="Nenhum paciente no critério." />
          }
        </CardBody>
      </Card>
    </div>
  );
}
