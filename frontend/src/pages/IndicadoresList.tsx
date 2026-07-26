import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { api } from "@/lib/api";
import { usePeriodo } from "@/contexts/PeriodoContext";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { fmtPct, fmtInt, cn } from "@/lib/utils";
import { CheckCircle2, AlertTriangle, ChevronRight, Award } from "lucide-react";

function notaColor(nota: number) {
  if (nota >= 8) return "text-emerald-600";
  if (nota >= 6) return "text-amber-600";
  return "text-rose-600";
}

export default function IndicadoresList() {
  const { ano, quadrimestre } = usePeriodo();
  const { data, isLoading } = useQuery({
    queryKey: ["isf-list", ano, quadrimestre],
    queryFn: () => api.listarISF(ano, quadrimestre),
  });

  const d: any = data;
  const isfFinal: number = typeof d?.isf_final === "number" ? d.isf_final : 0;
  const showCard = d && typeof d.isf_final === "number";

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-3 flex-wrap">
        <h1 className="text-2xl font-semibold">Indicadores ISF — {ano} / Q{quadrimestre}</h1>
        <span className="inline-flex items-center rounded-full border border-amber-200 bg-amber-50 px-2.5 py-0.5 text-xs font-medium text-amber-700">
          Legado — Previne Brasil (encerrado)
        </span>
      </div>
      <p className="text-xs text-slate-500 -mt-1">
        Modelo antigo, mantido para histórico. O repasse hoje segue o cofinanciamento SIAPS
        (Qualidade + Vínculo). Ver os componentes vigentes no menu.
      </p>
      {isLoading && <div className="text-slate-400">Calculando...</div>}

      {showCard && (
        <Card className="p-6 bg-gradient-to-br from-brand-50 to-slate-50 border-brand-200">
          <div className="flex items-center gap-4">
            <div className="h-14 w-14 rounded-full bg-white flex items-center justify-center border-2 border-brand-400">
              <Award className="h-7 w-7 text-brand-600" />
            </div>
            <div className="flex-1">
              <div className="text-sm text-slate-500 uppercase tracking-wide">ISF final do quadrimestre</div>
              <div className="flex items-baseline gap-2">
                <span className={cn("text-5xl font-bold", notaColor(isfFinal))}>{isfFinal.toFixed(2)}</span>
                <span className="text-slate-400 text-lg">/ 10</span>
              </div>
              <div className="text-xs text-slate-500 mt-1">
                Média das notas dos {d?.qt_indicadores ?? 7} indicadores (Previne Brasil)
              </div>
            </div>
          </div>
        </Card>
      )}

      <Card className="p-0 overflow-hidden">
        <table className="min-w-full text-sm">
          <thead className="bg-slate-50 text-left">
            <tr>
              <th className="px-4 py-3 font-medium text-slate-600">Código</th>
              <th className="px-4 py-3 font-medium text-slate-600">Indicador</th>
              <th className="px-4 py-3 font-medium text-slate-600">Num/Den</th>
              <th className="px-4 py-3 font-medium text-slate-600 text-right">Valor</th>
              <th className="px-4 py-3 font-medium text-slate-600 text-right">Meta</th>
              <th className="px-4 py-3 font-medium text-slate-600 text-right">Nota</th>
              <th className="px-4 py-3 font-medium text-slate-600">Status</th>
              <th className="px-4 py-3"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {data?.indicadores.map((ind: any) => {
              if (ind.erro) {
                return (
                  <tr key={ind.codigo}>
                    <td className="px-4 py-3 font-medium">{ind.codigo}</td>
                    <td colSpan={7} className="px-4 py-3 text-rose-600 text-xs">{ind.erro}</td>
                  </tr>
                );
              }
              const atingiu = ind.atingiu_meta;
              return (
                <tr key={ind.codigo} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-medium">{ind.codigo}</td>
                  <td className="px-4 py-3 text-slate-700">{ind.nome}</td>
                  <td className="px-4 py-3 text-slate-500 text-xs">{fmtInt(ind.numerador)} / {fmtInt(ind.denominador)}</td>
                  <td className={cn("px-4 py-3 text-right font-medium", atingiu ? "text-emerald-600" : "text-slate-800")}>{fmtPct(ind.valor)}</td>
                  <td className="px-4 py-3 text-right text-slate-500">{fmtPct(ind.meta, 0)}</td>
                  <td className={cn("px-4 py-3 text-right font-semibold", notaColor(ind.nota ?? 0))}>
                    {(ind.nota ?? 0).toFixed(2)}
                  </td>
                  <td className="px-4 py-3">
                    {atingiu ? <Badge variant="success"><CheckCircle2 className="h-3 w-3"/>OK</Badge>
                             : <Badge variant="warning"><AlertTriangle className="h-3 w-3"/>Abaixo</Badge>}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Link to={`/isf/${ind.codigo}`} className="text-brand-600 hover:underline inline-flex items-center text-xs">
                      Detalhar <ChevronRight className="h-3 w-3" />
                    </Link>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </Card>
    </div>
  );
}
