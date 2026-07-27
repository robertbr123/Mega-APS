import { useQuery } from "@tanstack/react-query";
import { useParams, Link } from "react-router-dom";
import { api, Indicador } from "@/lib/api";
import { usePeriodo } from "@/contexts/PeriodoContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { fmtInt, fmtPct, cn, conceitoClasses, conceitoCor, conceitoLabel } from "@/lib/utils";
import { CheckCircle2, AlertTriangle, ChevronRight, TrendingUp, Award } from "lucide-react";

function notaColor(nota: number) {
  if (nota >= 8) return "text-emerald-600";
  if (nota >= 6) return "text-amber-600";
  return "text-rose-600";
}
import { ResponsiveContainer, RadialBarChart, RadialBar, PolarAngleAxis } from "recharts";

function IndicatorMini({ ind }: { ind: Indicador }) {
  // Modelo vigente com conceito calculado → usa as 4 faixas; senão, binário (legado)
  const conc = ind.conceito || "";
  const usaConceito = !!conc;
  const atingiu = ind.atingiu_meta;
  // Preenchimento do medidor: por conceito (0,25/0,5/0,75/1,0) ou por valor/meta (legado)
  const pct = usaConceito
    ? (ind.conceito_valor ?? 0) * 100
    : Math.min(100, (ind.valor / (ind.meta || 1)) * 100);
  const color = usaConceito
    ? conceitoCor(conc)
    : atingiu ? "#10b981" : pct >= 70 ? "#f59e0b" : "#f43f5e";
  return (
    <Link to={`/indicador/${ind.codigo}`} className="group block">
      <Card className="transition-shadow group-hover:shadow-md h-full">
        <CardBody className="flex items-start gap-3">
          <div className="h-16 w-16 shrink-0">
            <ResponsiveContainer width="100%" height="100%">
              <RadialBarChart innerRadius="68%" outerRadius="100%" data={[{ v: pct, fill: color }]} startAngle={90} endAngle={-270}>
                <PolarAngleAxis type="number" domain={[0, 100]} angleAxisId={0} tick={false} />
                <RadialBar dataKey="v" cornerRadius={4} background={{ fill: "#f1f5f9" }} />
              </RadialBarChart>
            </ResponsiveContainer>
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-1.5">
              <span className="text-xs font-semibold text-slate-500">{ind.codigo}</span>
              {usaConceito
                ? <span className={cn("inline-flex items-center rounded-full border px-2 py-0.5 text-[10px] font-semibold", conceitoClasses(conc))}>{conceitoLabel(conc)}</span>
                : atingiu
                  ? <Badge variant="success"><CheckCircle2 className="h-3 w-3" /></Badge>
                  : <Badge variant="warning"><AlertTriangle className="h-3 w-3" /></Badge>}
            </div>
            <div className="text-sm font-medium text-slate-800 line-clamp-2 mt-0.5" title={ind.nome}>{ind.nome}</div>
            <div className="mt-1 flex items-baseline gap-2">
              <span className="text-xl font-semibold text-slate-800">
                {fmtPct(ind.valor)}
              </span>
              {ind.escore ? <span className="text-[10px] text-slate-400">escore {ind.escore.toFixed(2)}</span>
                          : <span className="text-[10px] text-slate-400">meta {fmtPct(ind.meta, 0)}</span>}
            </div>
            <div className="text-[11px] text-slate-500">
              {fmtInt(ind.numerador)} / {fmtInt(ind.denominador)}
            </div>
          </div>
          <ChevronRight className="h-4 w-4 text-slate-300 group-hover:text-brand-500 shrink-0" />
        </CardBody>
      </Card>
    </Link>
  );
}

const DESCRICOES: Record<string, { titulo: string; subtitulo: string; fonte: string }> = {
  ISF: {
    titulo: "ISF — Previne Brasil",
    subtitulo: "7 indicadores do modelo original de pagamento por desempenho",
    fonte: "Nota Técnica SAPS/MS — Previne Brasil",
  },
  QUALIDADE: {
    titulo: "Componente Qualidade · eSF e eAP",
    subtitulo: "7 indicadores de boas práticas das equipes de Saúde da Família / Atenção Primária",
    fonte: "Portaria GM/MS 7.639/2025 — SIAPS",
  },
  SAUDE_BUCAL: {
    titulo: "Componente Qualidade · Saúde Bucal",
    subtitulo: "6 indicadores de qualidade das equipes de Saúde Bucal (eSB)",
    fonte: "NT SAPS/MS 2025 — Saúde Bucal na APS",
  },
  EMULTI: {
    titulo: "Componente Qualidade · eMulti",
    subtitulo: "2 indicadores de atendimento das Equipes Multiprofissionais",
    fonte: "Portaria GM/MS 635/2023 — eMulti",
  },
  VINCULO: {
    titulo: "Vínculo e Acompanhamento Territorial (CVAT)",
    subtitulo: "Cobertura cadastral, acompanhamento ativo e atualização de cadastros",
    fonte: "Portaria GM/MS 7.639/2025 — SIAPS",
  },
};


export default function ComponentePage() {
  const { componente = "ISF" } = useParams();
  const { ano, quadrimestre } = usePeriodo();
  const { data, isLoading, error } = useQuery({
    queryKey: ["comp", componente, ano, quadrimestre],
    queryFn: () => api.listarComponente(componente, ano, quadrimestre),
  });

  if (isLoading) return <div className="text-slate-400">Calculando indicadores...</div>;
  if (error)    return <div className="text-rose-600">Erro: {(error as Error).message}</div>;

  const indicadores = (data!.indicadores as any[]).filter(i => "numerador" in i) as Indicador[];
  const atingidos = indicadores.filter(i => i.atingiu_meta).length;
  const total = indicadores.length;
  const media = indicadores.reduce((s, i) => s + i.valor, 0) / (total || 1);

  const info = DESCRICOES[componente] ?? { titulo: componente, subtitulo: "", fonte: "" };
  const isfFinal: number | undefined = (data as any)?.isf_final;
  const legado = componente === "ISF";
  const vig = data!.vigente;                       // agregado do modelo vigente (SIAPS)
  const vigNota = vig?.tipo === "CVAT" ? vig.escore : vig?.nota;
  // Distribuição por conceito (modelo vigente)
  const comConceito = indicadores.filter(i => i.conceito);
  const usaConceito = comConceito.length > 0;
  const cont = (c: string) => comConceito.filter(i => i.conceito === c).length;

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-3 flex-wrap">
          <h1 className="text-2xl font-semibold">{info.titulo}</h1>
          {legado
            ? <span className="inline-flex items-center rounded-full border border-amber-200 bg-amber-50 px-2.5 py-0.5 text-xs font-medium text-amber-700">Legado — Previne Brasil</span>
            : <span className="inline-flex items-center rounded-full border border-brand-200 bg-brand-50 px-2.5 py-0.5 text-xs font-medium text-brand-700">Vigente — SIAPS</span>}
        </div>
        <p className="text-sm text-slate-500">{info.subtitulo}</p>
        <p className="text-xs text-slate-400 mt-1">Fonte: {info.fonte} · {ano}/Q{quadrimestre}</p>
      </div>

      {legado && typeof isfFinal === "number" && (
        <Card className="p-6 bg-gradient-to-br from-brand-50 to-slate-50 border-brand-200">
          <div className="flex items-center gap-4">
            <div className="h-16 w-16 rounded-full bg-white flex items-center justify-center border-2 border-brand-400 shrink-0">
              <Award className="h-8 w-8 text-brand-600" />
            </div>
            <div className="flex-1">
              <div className="text-sm text-slate-500 uppercase tracking-wide font-medium">
                Nota final do quadrimestre
              </div>
              <div className="flex items-baseline gap-2">
                <span className={cn("text-5xl font-bold", notaColor(isfFinal))}>{isfFinal.toFixed(2)}</span>
                <span className="text-slate-400 text-xl">/ 10</span>
              </div>
              <div className="text-xs text-slate-500 mt-1">
                Média ponderada das notas dos {total} indicadores (fórmula Previne Brasil: valor/meta × 10, teto 10)
              </div>
            </div>
          </div>
        </Card>
      )}

      {!legado && vig && !vig.erro && typeof vigNota === "number" && (
        <Card className={cn("p-6 border", conceitoClasses(vig.conceito || ""))}>
          <div className="flex items-center gap-4">
            <div className="h-16 w-16 rounded-full bg-white/70 flex items-center justify-center border-2 shrink-0"
                 style={{ borderColor: conceitoCor(vig.conceito || "") }}>
              <Award className="h-8 w-8" style={{ color: conceitoCor(vig.conceito || "") }} />
            </div>
            <div className="flex-1">
              <div className="text-sm uppercase tracking-wide font-medium opacity-80">
                {vig.tipo === "CVAT" ? "Escore do Vínculo (CVAT)" : "Nota do componente (Qualidade)"}
              </div>
              <div className="flex items-baseline gap-2">
                <span className="text-5xl font-bold">{vigNota.toFixed(2)}</span>
                <span className="opacity-50 text-xl">/ 10</span>
                {vig.conceito && (
                  <span className={cn("ml-1 inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold", conceitoClasses(vig.conceito))}>
                    {conceitoLabel(vig.conceito)}
                  </span>
                )}
                {vig.ambito === "municipio" && (
                  <span className="inline-flex items-center rounded-full border border-slate-200 bg-white/60 px-2 py-0.5 text-[11px] font-medium text-slate-500">
                    âmbito município
                  </span>
                )}
              </div>
              <div className="text-xs opacity-70 mt-1">
                {vig.tipo === "CVAT"
                  ? `Cadastro ${(vig.escore_cadastro ?? 0).toFixed(2)} + Acompanhamento ${(vig.escore_acompanhamento ?? 0).toFixed(2)} · Portaria SAPS/MS 161/2024 (cálculo local aproximado)`
                  : `Σ(conceito × peso) ÷ Σ(peso) × 10 · bandas do modelo vigente (SIAPS)`}
              </div>
            </div>
          </div>
        </Card>
      )}

      {usaConceito ? (
        <Card>
          <CardHeader title="Distribuição por conceito (modelo vigente)" right={<Award className="h-5 w-5 text-brand-500"/>} />
          <CardBody>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {(["OTIMO","BOM","SUFICIENTE","REGULAR"] as const).map(c => (
                <div key={c} className={cn("rounded-lg border px-3 py-2", conceitoClasses(c))}>
                  <div className="text-2xl font-bold">{cont(c)}</div>
                  <div className="text-xs font-medium">{conceitoLabel(c)}</div>
                </div>
              ))}
            </div>
          </CardBody>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card>
            <CardHeader title="Metas atingidas" right={<CheckCircle2 className="h-5 w-5 text-emerald-500"/>} />
            <CardBody>
              <div className="text-3xl font-semibold">{atingidos} <span className="text-base text-slate-400 font-normal">/ {total}</span></div>
            </CardBody>
          </Card>
          <Card>
            <CardHeader title="Média geral" right={<TrendingUp className="h-5 w-5 text-brand-500"/>} />
            <CardBody><div className="text-3xl font-semibold">{fmtPct(media)}</div></CardBody>
          </Card>
          <Card>
            <CardHeader title="Pendentes" right={<AlertTriangle className="h-5 w-5 text-rose-500"/>} />
            <CardBody><div className="text-3xl font-semibold">{total - atingidos}</div></CardBody>
          </Card>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4">
        {indicadores.map(i => <IndicatorMini key={i.codigo} ind={i} />)}
        {(data!.indicadores as any[]).filter(i => i.erro).map((i: any) => (
          <Card key={i.codigo} className="border-rose-200">
            <CardBody>
              <div className="text-xs font-semibold text-rose-600">{i.codigo}</div>
              <div className="text-xs text-slate-500 mt-1">{i.erro?.slice(0, 150)}</div>
            </CardBody>
          </Card>
        ))}
      </div>
    </div>
  );
}
