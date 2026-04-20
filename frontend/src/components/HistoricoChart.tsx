import { useQuery } from "@tanstack/react-query";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine, CartesianGrid,
} from "recharts";
import { fmtPct } from "@/lib/utils";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export function HistoricoChart({ codigo, quadrimestres = 6 }: { codigo: string; quadrimestres?: number }) {
  const { data, isLoading } = useQuery({
    queryKey: ["hist", codigo, quadrimestres],
    queryFn: () => get<any>(`/indicadores/codigo/${codigo}/historico?quadrimestres=${quadrimestres}`),
    staleTime: 5 * 60_000,
  });
  const serie = (data?.serie ?? []).filter((s: any) => !s.erro);
  const meta = serie[0]?.meta ?? 0;

  return (
    <Card>
      <CardHeader title="Evolução histórica" subtitle={`Últimos ${quadrimestres} quadrimestres`} />
      <CardBody>
        {isLoading
          ? <div className="py-8 text-center text-slate-400 text-sm">Calculando histórico...</div>
          : (
            <div className="h-56">
              <ResponsiveContainer>
                <LineChart data={serie} margin={{ left: 0, right: 20, top: 10, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                  <YAxis tickFormatter={(v) => `${v}%`} tick={{ fontSize: 11 }} domain={[0, "auto"]} />
                  <Tooltip formatter={(v: number) => fmtPct(v)} />
                  <ReferenceLine y={meta} stroke="#f59e0b" strokeDasharray="4 4"
                    label={{ value: `meta ${fmtPct(meta, 0)}`, position: "right", fontSize: 10, fill: "#f59e0b" }} />
                  <Line type="monotone" dataKey="valor" stroke="#1d73f0" strokeWidth={2}
                    dot={{ r: 4 }} activeDot={{ r: 6 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
      </CardBody>
    </Card>
  );
}
