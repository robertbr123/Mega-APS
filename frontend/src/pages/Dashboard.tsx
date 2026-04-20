import { useQueries } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { api, Indicador } from "@/lib/api";
import { usePeriodo } from "@/contexts/PeriodoContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { fmtInt, fmtPct, cn } from "@/lib/utils";
import { CheckCircle2, AlertTriangle, TrendingUp, ChevronRight, Activity, Heart, Smile, UsersRound, Link2, Lock } from "lucide-react";
import { AlertasPanel } from "@/components/AlertasPanel";
import { useAuth } from "@/contexts/AuthContext";

const COMPONENTES = [
  { id: "ISF",         nome: "ISF · Previne Brasil",    icon: Activity,   cor: "text-brand-600" },
  { id: "QUALIDADE",   nome: "Qualidade eSF/eAP",       icon: Heart,      cor: "text-rose-600" },
  { id: "SAUDE_BUCAL", nome: "Saúde Bucal eSB",         icon: Smile,      cor: "text-amber-600" },
  { id: "EMULTI",      nome: "eMulti",                  icon: UsersRound, cor: "text-violet-600" },
  { id: "VINCULO",     nome: "Vínculo Territorial",     icon: Link2,      cor: "text-emerald-600" },
];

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
  const todos: Array<{ comp: string; ind: Indicador }> = [];
  qs.forEach((q, i) => {
    const compId = COMPONENTES[i].id;
    (q.data?.indicadores ?? []).forEach((ind: any) => {
      if (!ind.erro) todos.push({ comp: compId, ind });
    });
  });

  const atingidos = todos.filter(x => x.ind.atingiu_meta).length;
  const total = todos.length;
  const media = todos.reduce((s, x) => s + x.ind.valor, 0) / (total || 1);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Dashboard {ano} / Q{quadrimestre}</h1>
        <p className="text-sm text-slate-500">
          {temEscopo
            ? <>Visão <b>da sua equipe/UBS</b>. Os números refletem apenas os pacientes vinculados ao seu perfil.</>
            : <>Visão consolidada dos 5 componentes de indicadores da APS (todas as unidades).</>}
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

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader title="Metas atingidas" right={<CheckCircle2 className="h-5 w-5 text-emerald-500" />} />
          <CardBody>
            <div className="text-3xl font-semibold">{atingidos} <span className="text-base text-slate-400 font-normal">/ {total}</span></div>
            <div className="text-xs text-slate-500 mt-1">indicadores com meta alcançada</div>
          </CardBody>
        </Card>
        <Card>
          <CardHeader title="Média geral" right={<TrendingUp className="h-5 w-5 text-brand-500" />} />
          <CardBody>
            <div className="text-3xl font-semibold">{fmtPct(media)}</div>
            <div className="text-xs text-slate-500 mt-1">entre todos os {total} indicadores</div>
          </CardBody>
        </Card>
        <Card>
          <CardHeader title="Pendências" right={<AlertTriangle className="h-5 w-5 text-rose-500" />} />
          <CardBody>
            <div className="text-3xl font-semibold">{total - atingidos}</div>
            <div className="text-xs text-slate-500 mt-1">abaixo da meta</div>
          </CardBody>
        </Card>
      </div>

      <AlertasPanel />

      {/* Tiles por componente */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {COMPONENTES.map((c, i) => {
          const data = qs[i].data;
          const inds = (data?.indicadores ?? []).filter((x: any) => !x.erro) as Indicador[];
          const at = inds.filter(x => x.atingiu_meta).length;
          return (
            <Link key={c.id} to={`/comp/${c.id}`} className="block">
              <Card className="transition-shadow hover:shadow-md h-full">
                <CardBody className="flex gap-4">
                  <c.icon className={cn("h-10 w-10 shrink-0", c.cor)} />
                  <div className="flex-1">
                    <div className="flex items-center justify-between">
                      <div className="font-semibold text-slate-800">{c.nome}</div>
                      <ChevronRight className="h-4 w-4 text-slate-300" />
                    </div>
                    <div className="text-xs text-slate-500 mt-0.5">{inds.length} indicadores</div>
                    {!loading && inds.length > 0 && (
                      <div className="mt-2 flex gap-2 flex-wrap">
                        <Badge variant="success">{at} OK</Badge>
                        <Badge variant="warning">{inds.length - at} pendente{inds.length - at !== 1 ? "s" : ""}</Badge>
                      </div>
                    )}
                    {qs[i].isLoading && <div className="text-xs text-slate-400 mt-2">calculando...</div>}
                  </div>
                </CardBody>
              </Card>
            </Link>
          );
        })}
      </div>

      {/* Todos os indicadores numa lista compacta */}
      <Card>
        <CardHeader title="Todos os indicadores" subtitle={`${total} indicadores · ${atingidos} atingem a meta`} />
        <CardBody className="p-0">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left">
              <tr>
                <th className="px-4 py-2 font-medium text-slate-600">Cód.</th>
                <th className="px-4 py-2 font-medium text-slate-600">Componente</th>
                <th className="px-4 py-2 font-medium text-slate-600">Indicador</th>
                <th className="px-4 py-2 font-medium text-slate-600 text-right">Valor</th>
                <th className="px-4 py-2 font-medium text-slate-600 text-right">Meta</th>
                <th className="px-4 py-2 font-medium text-slate-600">Status</th>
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
                    <td className="px-4 py-2 text-xs text-slate-500">{compInfo?.nome ?? comp}</td>
                    <td className="px-4 py-2">{ind.nome}</td>
                    <td className={cn("px-4 py-2 text-right font-medium tabular-nums", ind.atingiu_meta ? "text-emerald-600" : "text-slate-800")}>{fmtPct(ind.valor)}</td>
                    <td className="px-4 py-2 text-right text-slate-500 tabular-nums">{fmtPct(ind.meta, 0)}</td>
                    <td className="px-4 py-2">
                      {ind.atingiu_meta
                        ? <Badge variant="success"><CheckCircle2 className="h-3 w-3"/>OK</Badge>
                        : <Badge variant="warning"><AlertTriangle className="h-3 w-3"/>Pendente</Badge>}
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
