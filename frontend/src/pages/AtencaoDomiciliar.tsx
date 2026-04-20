import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ColumnDef } from "@tanstack/react-table";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable } from "@/components/ui/DataTable";
import { Badge } from "@/components/ui/Badge";
import { fmtInt, fmtDate, calcAge, formatCNS } from "@/lib/utils";
import { Home } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export default function AtencaoDomiciliar() {
  const r = useQuery({ queryKey: ["ad", "resumo"], queryFn: () => get<any>("/ad/resumo") });
  const p = useQuery({ queryKey: ["ad", "pac"], queryFn: () => get<any>("/ad/pacientes") });

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <Home className="h-6 w-6 text-violet-600" /> Atenção Domiciliar
        </h1>
        <p className="text-sm text-slate-500">
          Acompanhamento de pacientes acamados e domiciliados (Modalidades AD1/AD2/AD3 · Port. MS 825/2016).
        </p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        <Card><CardBody><div className="text-xs text-slate-500">Atendimentos</div><div className="text-2xl font-semibold">{fmtInt(r.data?.total_atendimentos ?? 0)}</div></CardBody></Card>
        <Card><CardBody><div className="text-xs text-slate-500">Pacientes</div><div className="text-2xl font-semibold">{fmtInt(r.data?.pacientes_distintos ?? 0)}</div></CardBody></Card>
        <Card><CardBody><div className="text-xs text-slate-500">Acamados</div><div className="text-2xl font-semibold">{fmtInt(r.data?.acamados ?? 0)}</div></CardBody></Card>
        <Card><CardBody><div className="text-xs text-slate-500">Com feridas</div><div className="text-2xl font-semibold">{fmtInt(r.data?.com_feridas ?? 0)}</div></CardBody></Card>
        <Card><CardBody><div className="text-xs text-slate-500">Com sonda</div><div className="text-2xl font-semibold">{fmtInt(r.data?.com_sonda ?? 0)}</div></CardBody></Card>
      </div>

      <Card>
        <CardHeader title="Distribuição por modalidade" />
        <CardBody className="p-0">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left"><tr><th className="px-4 py-2 font-medium">Modalidade</th><th className="px-4 py-2 font-medium">Atendimentos</th></tr></thead>
            <tbody className="divide-y divide-slate-100">
              {(r.data?.por_modalidade ?? []).map((m: any) => (
                <tr key={m.modalidade}><td className="px-4 py-2 font-medium">{m.modalidade ?? "—"}</td><td className="px-4 py-2 tabular-nums">{fmtInt(m.n)}</td></tr>
              ))}
            </tbody>
          </table>
        </CardBody>
      </Card>

      <Card>
        <CardHeader title={`Pacientes em AD · ${p.data?.total ?? 0}`} />
        <CardBody className="p-0">
          <DataTable compact
            columns={[
              { accessorKey: "no_cidadao", header: "Paciente",
                cell: ({ row }) => row.original.id
                  ? <Link to={`/pacientes/${row.original.id}`} className="font-medium hover:underline">{row.original.no_cidadao || row.original.cns}</Link>
                  : <span>{row.original.no_cidadao || "—"}</span> },
              { accessorKey: "dt_nascimento", header: "Idade", cell: c => { const a = calcAge(c.getValue() as string); return a != null ? `${a}a` : "—"; } },
              { accessorKey: "modalidade", header: "Modalidade",
                cell: c => <Badge variant="info">{c.getValue() as string ?? "—"}</Badge> },
              { accessorKey: "st_condic_acamado", header: "Acamado",
                cell: c => c.getValue() === 1 ? <Badge variant="warning">sim</Badge> : "—" },
              { accessorKey: "st_condic_ulceras_feridas", header: "Feridas",
                cell: c => c.getValue() === 1 ? <Badge variant="danger">sim</Badge> : "—" },
              { accessorKey: "dt_ultimo", header: "Último atend.", cell: c => fmtDate(c.getValue() as string) },
              { accessorKey: "no_profissional", header: "Profissional" },
              { accessorKey: "no_equipe", header: "Equipe" },
            ] as ColumnDef<any, any>[]}
            data={p.data?.linhas ?? []} />
        </CardBody>
      </Card>
    </div>
  );
}
