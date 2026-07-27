import { useQueries } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { api, Indicador, AgregadoVigente } from "@/lib/api";
import { usePeriodo } from "@/contexts/PeriodoContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { fmtPct, cn, conceitoClasses, conceitoCor, conceitoLabel } from "@/lib/utils";
import { CheckCircle2, AlertTriangle, ChevronRight, Activity, Heart, Smile, UsersRound, Link2, Lock, Award } from "lucide-react";
import { AlertasPanel } from "@/components/AlertasPanel";
import { useAuth } from "@/contexts/AuthContext";

const COMPONENTES = [
  { id: "ISF",         nome: "ISF · Previne Brasil",    icon: Activity,   cor: "text-brand-600" },
  { id: "QUALIDADE",   nome: "Qualidade eSF/eAP",       icon: Heart,      cor: "text-rose-600" },
  { id: "SAUDE_BUCAL", nome: "Saúde Bucal eSB",         icon: Smile,      cor: "text-amber-600" },
  { id: "EMULTI",      nome: "eMulti",                  icon: UsersRound, cor: "text-violet-600" },
  { id: "VINCULO",     nome: "Vínculo Territorial",     icon: Link2,      cor: "text-emerald-600" },
];

const CONCEITOS = ["OTIMO", "BOM", "SUFICIENTE", "REGULAR"] as const;

// Headline de cada componente: nota/escore vigente (SIAPS) ou isf_final (legado).
function headline(compId: string, data: any): { valor?: number; conceito?: string; rotulo: string; legado: boolean; ambito?: string } {
  if (compId === "ISF") {
    return { valor: data?.isf_final, rotulo: "Nota Previne", legado: true };
  }
  const v: AgregadoVigente | undefined = data?.vigente;
  if (v && !v.erro) {
    const valor = v.tipo === "CVAT" ? v.escore : v.nota;
    return { valor, conceito: v.conceito, rotulo: v.tipo === "CVAT" ? "Escore CVAT" : "Nota", legado: false, ambito: v.ambito };
  }
  return { rotulo: "Nota", legado: false };
}

export default function Dashboard() {
  const { ano, quadrimestre } = usePeriodo();
  const { user } = useAuth();
  const temEscopo = !!(user?.cnes || user?.equipe_ine || user?.microarea);

  const qs = useQueries({
    queries: COMPONENTES.map(c => ({
      queryKey: ["comp", c.id, ano, quadrimestre],
      queryFn: () => api.listarComponente(c.id, ano, quadrimestre),
    })),
  });

  const loading = qs.some(q => q.isLoading);

  // Todos os indicadores (achatados) para a tabela e a distribuição.
  const todos: Array<{ comp: string; ind: Indicador }> = [];
  qs.forEach((q, i) => {
    const compId = COMPONENTES[i].id;
    (q.data?.indicadores ?? []).forEach((ind: any) => {
      if (!ind.erro) todos.push({ comp: compId, ind });
    });
  });

  // Distribuição por conceito (só indicadores do modelo vigente, que têm conceito).
  const comConceito = todos.filter(x => x.ind.conceito);
  const usaConceito = comConceito.length > 0;
  const contConceito = (c: string) => comConceito.filter(x => x.ind.conceito === c).length;

  // Nota média dos componentes vigentes (Qualidade/Bucal/eMulti/Vínculo).
  const notasVig: number[] = [];
  qs.forEach((q, i) => {
    if (COMPONENTES[i].id === "ISF") return;
    const h = headline(COMPONENTES[i].id, q.data);
    if (typeof h.valor === "number") notasVig.push(h.valor);
  });
  const notaMedia = notasVig.length ? notasVig.reduce((s, n) => s + n, 0) / notasVig.length : undefined;

  // Fallback binário (usado quando não há conceito — ex.: usuário com escopo de equipe).
  const atingidos = todos.filter(x => x.ind.atingiu_meta).length;

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-3 flex-wrap">
          <h1 className="text-2xl font-semibold">Dashboard {ano} / Q{quadrimestre}</h1>
          <span className="inline-flex items-center rounded-full border border-brand-200 bg-brand-50 px-2.5 py-0.5 text-xs font-medium text-brand-700">
            Modelo vigente · SIAPS
          </span>
        </div>
        <p className="text-sm text-slate-500">
          {temEscopo
            ? <>Visão <b>da sua equipe/UBS</b>. Os números refletem apenas os pacientes vinculados ao seu perfil.</>
            : <>Panorama dos componentes de qualidade e vínculo da APS (todas as unidades).</>}
        </p>
      </div>

      {temEscopo && (
        <div className="bg-brand-50 border border-brand-200 rounded-lg p-3 text-sm flex items-center gap-2 text-brand-900">
          <Lock className="h-4 w-4" />
          <span>
            <b>Dashboard restrito ao seu vínculo:</b>
            {user?.cnes && <> UBS <code className="bg-white px-1 rounded">{user.cnes}</code></>}
            {user?.equipe_ine && <> · Equipe <code className="bg-white px-1 rounded">{user.equipe_ine}</code></>}
            {user?.microarea && <> · Microárea {user.microarea}</>}
            <span className="text-xs text-slate-500 ml-2">(admin/gestor veem tudo)</span>
          </span>
        </div>
      )}

      {/* Panorama vigente: nota média + distribuição por conceito (fallback binário no escopo) */}
      {usaConceito ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Nota média dos componentes vigentes */}
          <Card>
            <CardHeader title="Nota média · vigente" right={<Award className="h-5 w-5 text-brand-500" />} />
            <CardBody>
              <div className="flex items-baseline gap-2">
                <span className="text-4xl font-bold tabular-nums text-slate-800">
                  {typeof notaMedia === "number" ? notaMedia.toFixed(1) : "—"}
                </span>
                <span className="text-slate-400 text-lg">/ 10</span>
              </div>
              <div className="text-xs text-slate-500 mt-1">
                média de {notasVig.length} componente{notasVig.length !== 1 ? "s" : ""} (Qualidade, Bucal, eMulti, Vínculo)
              </div>
            </CardBody>
          </Card>

          {/* Distribuição por conceito: barra empilhada + legenda rotulada */}
          <Card className="lg:col-span-2">
            <CardHeader
              title="Distribuição por conceito"
              subtitle={`${comConceito.length} indicadores do modelo vigente`}
              right={<Award className="h-5 w-5 text-brand-500" />}
            />
            <CardBody>
              <ConceitoBar
                itens={CONCEITOS.map(c => ({ conceito: c, n: contConceito(c) }))}
                total={comConceito.length}
              />
            </CardBody>
          </Card>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Card>
            <CardHeader title="Metas atingidas" right={<CheckCircle2 className="h-5 w-5 text-emerald-500" />} />
            <CardBody><div className="text-3xl font-semibold">{atingidos} <span className="text-base text-slate-400 font-normal">/ {todos.length}</span></div></CardBody>
          </Card>
          <Card>
            <CardHeader title="Indicadores" right={<Activity className="h-5 w-5 text-brand-500" />} />
            <CardBody><div className="text-3xl font-semibold">{todos.length}</div></CardBody>
          </Card>
          <Card>
            <CardHeader title="Pendências" right={<AlertTriangle className="h-5 w-5 text-rose-500" />} />
            <CardBody><div className="text-3xl font-semibold">{todos.length - atingidos}</div></CardBody>
          </Card>
        </div>
      )}

      <AlertasPanel />

      {/* Tiles por componente — nota/escore + conceito (SIAPS) */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {COMPONENTES.map((c, i) => {
          const data = qs[i].data;
          const inds = (data?.indicadores ?? []).filter((x: any) => !x.erro) as Indicador[];
          const h = headline(c.id, data);
          const temNota = typeof h.valor === "number";
          return (
            <Link key={c.id} to={`/comp/${c.id}`} className="block">
              <Card className="transition-shadow hover:shadow-md h-full">
                <CardBody className="flex gap-4">
                  <c.icon className={cn("h-10 w-10 shrink-0", c.cor)} />
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between gap-2">
                      <div className="font-semibold text-slate-800 truncate">{c.nome}</div>
                      <ChevronRight className="h-4 w-4 text-slate-300 shrink-0" />
                    </div>
                    <div className="flex items-center gap-2 mt-0.5 flex-wrap">
                      <span className={cn(
                        "inline-flex items-center rounded-full border px-1.5 py-0.5 text-[10px] font-medium",
                        h.legado ? "border-amber-200 bg-amber-50 text-amber-700" : "border-brand-200 bg-brand-50 text-brand-700",
                      )}>
                        {h.legado ? "Legado" : "Vigente"}
                      </span>
                      {h.ambito === "municipio" && (
                        <span className="inline-flex items-center rounded-full border border-slate-200 bg-slate-50 px-1.5 py-0.5 text-[10px] font-medium text-slate-500">
                          município
                        </span>
                      )}
                      <span className="text-xs text-slate-500">{inds.length} indicadores</span>
                    </div>

                    {qs[i].isLoading ? (
                      <div className="text-xs text-slate-400 mt-3">calculando...</div>
                    ) : temNota ? (
                      <div className="mt-2 flex items-center gap-2">
                        <span className="text-3xl font-bold tabular-nums" style={{ color: h.conceito ? conceitoCor(h.conceito) : undefined }}>
                          {h.valor!.toFixed(2)}
                        </span>
                        <span className="text-slate-400 text-sm">/ 10</span>
                        {h.conceito && (
                          <span className={cn("ml-auto inline-flex items-center rounded-full border px-2 py-0.5 text-[11px] font-semibold", conceitoClasses(h.conceito))}>
                            {conceitoLabel(h.conceito)}
                          </span>
                        )}
                      </div>
                    ) : (
                      <div className="text-xs text-slate-400 mt-3">{h.rotulo} indisponível neste escopo</div>
                    )}
                  </div>
                </CardBody>
              </Card>
            </Link>
          );
        })}
      </div>

      {/* Tabela de todos os indicadores — com conceito */}
      <Card>
        <CardHeader
          title="Todos os indicadores"
          subtitle={usaConceito ? `${todos.length} indicadores · conceito do modelo vigente` : `${todos.length} indicadores · ${atingidos} atingem a meta`}
        />
        <CardBody className="p-0 overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left">
              <tr>
                <th className="px-4 py-2 font-medium text-slate-600">Cód.</th>
                <th className="px-4 py-2 font-medium text-slate-600">Componente</th>
                <th className="px-4 py-2 font-medium text-slate-600">Indicador</th>
                <th className="px-4 py-2 font-medium text-slate-600 text-right">Valor</th>
                <th className="px-4 py-2 font-medium text-slate-600">{usaConceito ? "Conceito" : "Status"}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {todos.map(({ comp, ind }) => {
                const compInfo = COMPONENTES.find(c => c.id === comp);
                return (
                  <tr key={ind.codigo} className="hover:bg-slate-50">
                    <td className="px-4 py-2 font-medium">
                      <Link to={`/indicador/${ind.codigo}`} className="text-brand-700 hover:underline">{ind.codigo}</Link>
                    </td>
                    <td className="px-4 py-2 text-xs text-slate-500 whitespace-nowrap">{compInfo?.nome ?? comp}</td>
                    <td className="px-4 py-2">{ind.nome}</td>
                    <td className="px-4 py-2 text-right font-medium tabular-nums text-slate-800">{fmtPct(ind.valor)}</td>
                    <td className="px-4 py-2">
                      {ind.conceito
                        ? <span className={cn("inline-flex items-center rounded-full border px-2 py-0.5 text-[11px] font-semibold", conceitoClasses(ind.conceito))}>{conceitoLabel(ind.conceito)}</span>
                        : ind.atingiu_meta
                          ? <Badge variant="success"><CheckCircle2 className="h-3 w-3" />OK</Badge>
                          : <Badge variant="warning"><AlertTriangle className="h-3 w-3" />Pendente</Badge>}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </CardBody>
      </Card>
    </div>
  );
}

// Barra de distribuição por conceito: status palette (Ótimo→Regular), segmentos com
// 2px de respiro entre si, pontas arredondadas e legenda rotulada (identidade nunca só por cor).
function ConceitoBar({ itens, total }: { itens: { conceito: string; n: number }[]; total: number }) {
  const comValor = itens.filter(i => i.n > 0);
  return (
    <div>
      <div className="flex h-3.5 w-full gap-[2px] overflow-hidden rounded-full">
        {total === 0
          ? <div className="flex-1 rounded-full bg-slate-100" />
          : comValor.map(i => (
              <div
                key={i.conceito}
                className="h-full rounded-[3px]"
                style={{ backgroundColor: conceitoCor(i.conceito), flexGrow: i.n, flexBasis: 0, minWidth: 6 }}
                title={`${conceitoLabel(i.conceito)}: ${i.n}`}
              />
            ))}
      </div>
      <div className="mt-3 grid grid-cols-2 sm:grid-cols-4 gap-2">
        {itens.map(i => {
          const pct = total ? Math.round((100 * i.n) / total) : 0;
          return (
            <div key={i.conceito} className="flex items-center gap-2">
              <span className="h-2.5 w-2.5 shrink-0 rounded-sm" style={{ backgroundColor: conceitoCor(i.conceito) }} />
              <span className="text-sm font-semibold tabular-nums text-slate-800">{i.n}</span>
              <span className="text-xs text-slate-500 truncate">{conceitoLabel(i.conceito)}</span>
              <span className="ml-auto text-[11px] text-slate-400 tabular-nums">{pct}%</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
