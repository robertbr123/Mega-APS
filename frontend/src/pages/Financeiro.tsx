import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { usePeriodo } from "@/contexts/PeriodoContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Input } from "@/components/ui/Input";
import { fmtInt, cn } from "@/lib/utils";
import { DollarSign, TrendingDown, Award } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

const brl = (v: number) => new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: 0 }).format(v);

const CLASS_CORES: Record<string, string> = {
  OTIMO: "success", BOM: "info", REGULAR: "warning", SUFICIENTE: "warning", INSUFICIENTE: "danger",
};

export default function Financeiro() {
  const { ano, quadrimestre } = usePeriodo();
  const [equipes, setEquipes] = useState(14);

  const { data, isLoading } = useQuery({
    queryKey: ["fin", ano, quadrimestre, equipes],
    queryFn: () => get<any>(`/financeiro/simular/${ano}/${quadrimestre}?equipes=${equipes}`),
  });

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <DollarSign className="h-6 w-6 text-emerald-600" /> Simulador Financeiro · Previne Brasil
        </h1>
        <p className="text-sm text-slate-500">
          Estimativa de repasse federal baseado nos indicadores de Qualidade + PAB + Vínculo ·
          Valores aproximados conforme Portaria GM/MS 7.639/2025.
        </p>
      </div>

      <Card>
        <CardHeader title="Parâmetros" />
        <CardBody>
          <div className="flex items-end gap-3 flex-wrap">
            <div>
              <label className="text-xs text-slate-600">Quadrimestre</label>
              <div className="text-sm font-medium py-1.5">{ano}/Q{quadrimestre}</div>
            </div>
            <div>
              <label className="text-xs text-slate-600">Nº de equipes eSF/eAP/eMulti</label>
              <Input type="number" value={equipes} onChange={(e) => setEquipes(Number(e.target.value))} className="w-24" />
            </div>
          </div>
        </CardBody>
      </Card>

      {isLoading && <Card><CardBody className="text-center py-6 text-slate-400">Calculando...</CardBody></Card>}

      {data && (
        <>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <Card className="border-l-4 border-l-emerald-500">
              <CardBody>
                <div className="text-xs text-slate-500 flex items-center gap-1"><Award className="h-3 w-3"/>Classificação</div>
                <Badge variant={CLASS_CORES[data.classificacao] as any ?? "neutral"} className="mt-1 text-sm px-3 py-1">
                  {data.classificacao}
                </Badge>
                <div className="text-xs text-slate-500 mt-1">
                  {data.metas_atingidas}/{data.total_indicadores} metas ({data.pct_atingidas}%)
                </div>
              </CardBody>
            </Card>
            <Card>
              <CardBody>
                <div className="text-xs text-slate-500">Qualidade / equipe</div>
                <div className="text-2xl font-semibold">{brl(data.repasse_por_equipe)}</div>
                <div className="text-[10px] text-slate-400">por quadrimestre</div>
              </CardBody>
            </Card>
            <Card>
              <CardBody>
                <div className="text-xs text-slate-500">Qualidade total</div>
                <div className="text-2xl font-semibold text-emerald-600">{brl(data.total_qualidade)}</div>
                <div className="text-[10px] text-slate-400">{data.equipes} equipes</div>
              </CardBody>
            </Card>
            <Card>
              <CardBody>
                <div className="text-xs text-slate-500">PAB + Vínculo</div>
                <div className="text-2xl font-semibold">{brl(data.pab_fixo_quadrimestre + data.vinculo_territorial)}</div>
                <div className="text-[10px] text-slate-400">pop. {fmtInt(data.populacao)}</div>
              </CardBody>
            </Card>
          </div>

          <Card className="bg-gradient-to-r from-emerald-50 to-brand-50 border-emerald-200">
            <CardBody className="flex items-center justify-between flex-wrap gap-3">
              <div>
                <div className="text-xs text-emerald-900/70">Repasse total estimado neste quadrimestre</div>
                <div className="text-4xl font-bold text-emerald-700">{brl(data.total_quadrimestre)}</div>
                <div className="text-xs text-slate-500 mt-1">Anual estimado: <b>{brl(data.total_anual_estimado)}</b></div>
              </div>
              <div>
                <div className="text-xs text-slate-500 text-right">Impacto de metas não atingidas</div>
                <div className="text-lg font-semibold text-rose-600 text-right">
                  <TrendingDown className="inline h-4 w-4 mr-1"/>
                  {brl(data.impacto_por_indicador.reduce((s: number, i: any) => s + i.impacto_estimado, 0))}
                </div>
              </div>
            </CardBody>
          </Card>

          <Card>
            <CardHeader title="Impacto por indicador"
              subtitle="Ordenado pelo valor que deixaria de ser recebido (maior = pior)" />
            <CardBody className="p-0">
              <table className="w-full text-sm">
                <thead className="bg-slate-50 text-left">
                  <tr>
                    <th className="px-4 py-2 font-medium">Cód.</th>
                    <th className="px-4 py-2 font-medium">Indicador</th>
                    <th className="px-4 py-2 font-medium text-right">Atual</th>
                    <th className="px-4 py-2 font-medium text-right">Meta</th>
                    <th className="px-4 py-2 font-medium text-right">Gap</th>
                    <th className="px-4 py-2 font-medium">Status</th>
                    <th className="px-4 py-2 font-medium text-right">Impacto</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.impacto_por_indicador.map((i: any) => (
                    <tr key={i.codigo} className={cn(!i.atingiu && "bg-rose-50/40")}>
                      <td className="px-4 py-2 font-medium">{i.codigo}</td>
                      <td className="px-4 py-2 text-xs">{i.nome}</td>
                      <td className="px-4 py-2 text-right tabular-nums">{i.valor_atual?.toFixed(1)}%</td>
                      <td className="px-4 py-2 text-right tabular-nums">{i.meta?.toFixed(0)}%</td>
                      <td className={cn("px-4 py-2 text-right tabular-nums", i.gap_pp > 0 ? "text-rose-600" : "text-emerald-600")}>
                        {i.gap_pp > 0 ? "-" : "+"}{Math.abs(i.gap_pp).toFixed(1)}pp
                      </td>
                      <td className="px-4 py-2">
                        {i.atingiu ? <Badge variant="success">OK</Badge> : <Badge variant="warning">pendente</Badge>}
                      </td>
                      <td className={cn("px-4 py-2 text-right tabular-nums font-medium",
                        i.impacto_estimado > 0 ? "text-rose-600" : "text-slate-400")}>
                        {i.impacto_estimado > 0 ? `-${brl(i.impacto_estimado)}` : "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardBody>
          </Card>

          <div className="text-xs text-slate-400 italic">
            Valores aproximados baseados na literatura da SAPS/MS. O valor real do repasse pode variar
            conforme publicação oficial da portaria, parâmetros por equipe, IED municipal e pactuações locais.
          </div>
        </>
      )}
    </div>
  );
}
