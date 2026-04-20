import { useQuery } from "@tanstack/react-query";
import { usePeriodo } from "@/contexts/PeriodoContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { DataTable } from "@/components/ui/DataTable";
import { ColumnDef } from "@tanstack/react-table";
import { fmtInt, fmtPct, fmtDate, cn } from "@/lib/utils";
import { CheckCircle2, AlertTriangle, School, Star } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export default function PSE() {
  const { ano, quadrimestre } = usePeriodo();

  const ind = useQuery({ queryKey: ["pse", ano, quadrimestre],
    queryFn: () => get<any>(`/pse/${ano}/${quadrimestre}`) });
  const det = useQuery({ queryKey: ["pse-detalhe", ano, quadrimestre],
    queryFn: () => get<any>(`/pse/${ano}/${quadrimestre}/detalhe`) });

  const p1 = ind.data?.PSE_1, p2 = ind.data?.PSE_2;
  const acoes = ind.data?.acoes_14 ?? [];

  const cols: ColumnDef<any, any>[] = [
    { accessorKey: "escola", header: "Escola", cell: (c) => <span className="font-medium">{c.getValue() || "—"}</span> },
    { accessorKey: "nu_inep", header: "INEP" },
    { accessorKey: "qt_atividades", header: "Atividades", cell: (c) => fmtInt(c.getValue() as number) },
    { accessorKey: "dias_com_acao", header: "Dias com ação" },
    { accessorKey: "ultima", header: "Última", cell: (c) => fmtDate(c.getValue() as string) },
    { accessorKey: "temas", header: "Temas" },
  ];

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold">PSE — Programa Saúde na Escola</h1>
        <p className="text-sm text-slate-500">Ciclo 2025/2026 · NT SAPS/MS nº 30/2024 · {ano}/Q{quadrimestre}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader title="Escolas pactuadas" right={<School className="h-5 w-5 text-brand-500" />} />
          <CardBody><div className="text-3xl font-semibold">{fmtInt(ind.data?.escolas_pactuadas ?? 0)}</div></CardBody>
        </Card>
        {[p1, p2].filter(Boolean).map((p: any) => {
          const ok = p.valor >= p.meta;
          return (
            <Card key={p.codigo}>
              <CardHeader
                title={<span className="text-xs">{p.codigo}</span>}
                subtitle={p.nome}
                right={ok ? <CheckCircle2 className="h-5 w-5 text-emerald-500"/> : <AlertTriangle className="h-5 w-5 text-rose-500"/>}
              />
              <CardBody>
                <div className={cn("text-3xl font-semibold", ok ? "text-emerald-600" : "text-slate-800")}>{fmtPct(p.valor)}</div>
                <div className="text-xs text-slate-500 mt-1">
                  {fmtInt(p.numerador)}/{fmtInt(p.denominador)} · meta {fmtPct(p.meta, 0)}
                </div>
              </CardBody>
            </Card>
          );
        })}
      </div>

      <Card>
        <CardHeader title="14 ações do PSE 2025/2026" subtitle="As marcadas com estrela são ações prioritárias" />
        <CardBody>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
            {acoes.map((a: any) => (
              <div key={a.codigo} className="flex items-start gap-2 p-2 rounded-md border border-slate-200 bg-slate-50">
                <span className={cn("text-xs font-semibold w-5 text-center", a.prioritaria ? "text-amber-600" : "text-slate-500")}>
                  {a.codigo}
                </span>
                <div className="flex-1">
                  <div className="text-sm font-medium flex items-center gap-1.5">
                    {a.nome}
                    {a.prioritaria && <Star className="h-3 w-3 text-amber-500 fill-amber-400" />}
                  </div>
                  {a.prioritaria && <Badge variant="warning" className="text-[10px] mt-0.5">Prioritária</Badge>}
                </div>
              </div>
            ))}
          </div>
        </CardBody>
      </Card>

      <Card>
        <CardHeader title="Escolas com ações registradas" subtitle={`${det.data?.escolas?.length ?? 0} escolas ativas no período`} />
        <CardBody className="p-0">
          {det.isLoading
            ? <div className="p-6 text-center text-slate-400">Carregando...</div>
            : <DataTable columns={cols} data={det.data?.escolas ?? []} compact empty="Sem ações registradas neste período." />
          }
        </CardBody>
      </Card>
    </div>
  );
}
