import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { fmtPct, fmtInt, cn } from "@/lib/utils";
import { Trophy, Medal, Users as UsersIcon, Building2 } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

type Por = "equipe" | "ubs";

export function RankingEquipes({ codigo, ano, quadrimestre }: {
  codigo: string; ano: number; quadrimestre: number;
}) {
  const [por, setPor] = useState<Por>("equipe");
  const { data, isLoading } = useQuery({
    queryKey: ["rank", codigo, ano, quadrimestre, por],
    queryFn: () => get<any>(`/indicadores/codigo/${codigo}/${ano}/${quadrimestre}/ranking?por=${por}`),
  });

  const ranking = (data?.ranking ?? []).filter((r: any) => r.denominador > 0);
  const max = Math.max(...ranking.map((r: any) => r.valor), 1);

  return (
    <Card>
      <CardHeader
        title="Comparativo entre equipes"
        subtitle={`Ranking por ${por === "equipe" ? "Equipe" : "UBS"}`}
        right={
          <div className="flex gap-1 p-0.5 bg-slate-100 rounded-md">
            <button onClick={() => setPor("equipe")}
              className={cn("px-2 py-1 rounded text-xs inline-flex items-center gap-1",
                por === "equipe" ? "bg-white shadow text-brand-700 font-medium" : "text-slate-600")}>
              <UsersIcon className="h-3 w-3" /> Equipes
            </button>
            <button onClick={() => setPor("ubs")}
              className={cn("px-2 py-1 rounded text-xs inline-flex items-center gap-1",
                por === "ubs" ? "bg-white shadow text-brand-700 font-medium" : "text-slate-600")}>
              <Building2 className="h-3 w-3" /> UBS
            </button>
          </div>
        } />
      <CardBody>
        {isLoading && <div className="text-center text-slate-400 py-4">Calculando...</div>}
        {!isLoading && ranking.length === 0 && <div className="text-center text-slate-400 py-4 text-sm">Sem dados para comparar.</div>}
        <div className="space-y-1.5">
          {ranking.map((r: any, i: number) => {
            const largura = (r.valor / max) * 100;
            const medalha = i === 0 ? <Trophy className="h-3.5 w-3.5 text-amber-500" />
                          : i === 1 ? <Medal className="h-3.5 w-3.5 text-slate-400" />
                          : i === 2 ? <Medal className="h-3.5 w-3.5 text-amber-700" />
                          : <span className="text-xs text-slate-400 w-3.5 text-center">{r.posicao}</span>;
            return (
              <div key={r.codigo} className="flex items-center gap-2 text-sm">
                <div className="w-5 flex justify-center">{medalha}</div>
                <div className="w-44 truncate text-xs">{r.nome}</div>
                <div className="flex-1 bg-slate-100 rounded-full h-4 relative overflow-hidden">
                  <div
                    className={cn("h-full rounded-full",
                      r.atingiu ? "bg-emerald-400" : r.valor >= r.meta * 0.7 ? "bg-amber-400" : "bg-rose-400")}
                    style={{ width: `${largura}%` }}
                  />
                  <span className="absolute inset-0 flex items-center justify-end pr-2 text-xs font-medium tabular-nums">
                    {fmtPct(r.valor)}
                  </span>
                </div>
                <div className="text-xs text-slate-500 tabular-nums w-20 text-right">
                  {fmtInt(r.numerador)}/{fmtInt(r.denominador)}
                </div>
              </div>
            );
          })}
        </div>
      </CardBody>
    </Card>
  );
}
