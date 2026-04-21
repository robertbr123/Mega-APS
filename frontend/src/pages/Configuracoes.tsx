import { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { useToast } from "@/contexts/ToastContext";
import { Save, Database, RefreshCw, Settings2, Clock, Trash2, Zap } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}
async function req<T>(url: string, method: string, body?: any): Promise<T> {
  const r = await fetch(`/api${url}`, {
    method, headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail || r.statusText);
  return r.json();
}

export default function Configuracoes() {
  const qc = useQueryClient();
  const toast = useToast();
  const cfg = useQuery({ queryKey: ["cfg"], queryFn: () => get<any>("/config") });
  const mvs = useQuery({ queryKey: ["mvs"], queryFn: () => get<any>("/admin/mvs/status") });
  const indCache = useQuery({ queryKey: ["ind-cache"], queryFn: () => get<any>("/admin/indicadores/cache") });
  const warmupStatus = useQuery({ queryKey: ["warmup-status"], queryFn: () => get<any>("/admin/indicadores/cache/warmup-status"), refetchInterval: 10_000 });

  const [municipio, setMunicipio] = useState<any>({});
  const [metas, setMetas] = useState<Record<string, number>>({});
  const [cacheAno, setCacheAno] = useState(new Date().getFullYear());
  const [cacheQ, setCacheQ] = useState(Math.ceil((new Date().getMonth() + 1) / 4));

  useEffect(() => {
    if (cfg.data) {
      setMunicipio(cfg.data.municipio);
      setMetas({ ...cfg.data.metas });
    }
  }, [cfg.data]);

  const save = useMutation({
    mutationFn: (b: any) => req("/config", "PUT", b),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["cfg"] });
      toast.success("Configurações salvas");
    },
    onError: (e: Error) => toast.error("Erro ao salvar", e.message),
  });

  const criarMvs = useMutation({
    mutationFn: () => req("/admin/mvs/criar", "POST"),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["mvs"] }); toast.success("Views materializadas criadas"); },
    onError: (e: Error) => toast.error("Falha", e.message),
  });
  const refreshMvs = useMutation({
    mutationFn: () => req<any>("/admin/mvs/refresh", "POST"),
    onSuccess: (data: any) => {
      qc.invalidateQueries({ queryKey: ["mvs"] });
      toast.success("Views atualizadas", `${data.total_ms}ms total`);
    },
    onError: (e: Error) => toast.error("Falha", e.message),
  });

  const aquecer = useMutation({
    mutationFn: (forcar: boolean) =>
      req<any>(`/admin/indicadores/cache/aquecer?forcar=${forcar}`, "POST"),
    onSuccess: () => {
      setTimeout(() => qc.invalidateQueries({ queryKey: ["warmup-status"] }), 3000);
      setTimeout(() => qc.invalidateQueries({ queryKey: ["ind-cache"] }), 3000);
      toast.success("Aquecimento iniciado", "Calculando em background — aguarde alguns instantes");
    },
    onError: (e: Error) => toast.error("Falha", e.message),
  });

  const invalidarCache = useMutation({
    mutationFn: (p: { ano?: number; quadrimestre?: number }) => {
      const qs = p.ano ? `?ano=${p.ano}&quadrimestre=${p.quadrimestre}` : "";
      return req<any>(`/admin/indicadores/cache/invalidar${qs}`, "POST");
    },
    onSuccess: (d: any) => {
      qc.invalidateQueries({ queryKey: ["ind-cache"] });
      qc.invalidateQueries({ queryKey: ["isf-list"] });
      const n = Array.isArray(d.invalidadas) ? d.invalidadas.length : "todas";
      toast.success("Cache invalidado", `${n} entrada(s) removida(s)`);
    },
    onError: (e: Error) => toast.error("Falha", e.message),
  });

  const recalcularCache = useMutation({
    mutationFn: (p: { ano: number; quadrimestre: number }) =>
      req<any>(`/admin/indicadores/cache/recalcular?ano=${p.ano}&quadrimestre=${p.quadrimestre}`, "POST"),
    onSuccess: (d: any) => {
      qc.invalidateQueries({ queryKey: ["ind-cache"] });
      qc.invalidateQueries({ queryKey: ["isf-list"] });
      const erros = d.erros?.length ? ` (${d.erros.length} erros)` : "";
      toast.success("Cache recalculado", `${d.periodo}${erros}`);
    },
    onError: (e: Error) => toast.error("Falha ao recalcular", e.message),
  });

  const entradas: any[] = indCache.data?.entradas ?? [];

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold flex items-center gap-2">
        <Settings2 className="h-6 w-6 text-brand-600" /> Configurações do sistema
      </h1>

      <Card>
        <CardHeader title="Município" />
        <CardBody className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <div>
            <label className="text-xs text-slate-600">Nome</label>
            <Input value={municipio.nome || ""} onChange={(e) => setMunicipio({ ...municipio, nome: e.target.value })} />
          </div>
          <div>
            <label className="text-xs text-slate-600">IBGE</label>
            <Input value={municipio.ibge || ""} onChange={(e) => setMunicipio({ ...municipio, ibge: e.target.value })} />
          </div>
          <div>
            <label className="text-xs text-slate-600">População estimada</label>
            <Input type="number" value={municipio.populacao || 0}
              onChange={(e) => setMunicipio({ ...municipio, populacao: Number(e.target.value) })} />
          </div>
        </CardBody>
      </Card>

      <Card>
        <CardHeader title="Metas dos indicadores"
          subtitle="Valores em %. Indicadores invertidos (B3) a meta é teto — menor é melhor." />
        <CardBody className="grid grid-cols-1 md:grid-cols-3 gap-2">
          {Object.entries(metas).sort().map(([cod, valor]) => (
            <div key={cod} className="flex items-center gap-2">
              <label className="text-xs font-medium w-16">{cod}</label>
              <Input type="number" step="0.1" min="0" max="100"
                value={valor}
                onChange={(e) => setMetas({ ...metas, [cod]: Number(e.target.value) })}
                className="flex-1" />
              <span className="text-xs text-slate-400">%</span>
            </div>
          ))}
        </CardBody>
      </Card>

      <div className="flex justify-end">
        <Button onClick={() => save.mutate({ municipio, metas })} disabled={save.isPending}>
          <Save className="h-3.5 w-3.5" /> {save.isPending ? "Salvando..." : "Salvar configurações"}
        </Button>
      </div>

      {/* ===== Cache de Indicadores ===== */}
      <Card>
        <CardHeader
          title={
            <span className="inline-flex items-center gap-2">
              <Clock className="h-4 w-4" /> Cache de indicadores (24 h)
              {warmupStatus.data && (
                <span className={cn(
                  "ml-2 inline-block px-2 py-0.5 rounded-full text-xs font-medium",
                  warmupStatus.data.cache_pronto ? "bg-green-100 text-green-700" : "bg-amber-100 text-amber-700"
                )}>
                  {warmupStatus.data.cache_pronto ? `✓ Pronto — ${warmupStatus.data.periodo_atual}` : `⏳ Aguardando — ${warmupStatus.data.periodo_atual}`}
                </span>
              )}
            </span>
          }
          subtitle="Resultados dos indicadores ISF ficam armazenados por 24 h. O servidor pré-calcula automaticamente 15s após iniciar e todo dia às 03h."
          right={
            <div className="flex items-center gap-2 flex-wrap justify-end">
              <Button variant="secondary" size="sm"
                onClick={() => aquecer.mutate(false)}
                disabled={aquecer.isPending}>
                <Zap className={cn("h-3 w-3", aquecer.isPending && "animate-pulse")} />
                {aquecer.isPending ? "Aquecendo…" : "Aquecer agora"}
              </Button>
              <div className="flex items-center gap-1 border rounded px-2 py-1 text-xs">
                <span className="text-slate-500">Ano</span>
                <input type="number" className="w-16 text-center bg-transparent outline-none" value={cacheAno}
                  onChange={e => setCacheAno(Number(e.target.value))} />
                <span className="text-slate-500">Q</span>
                <select className="bg-transparent outline-none text-xs" value={cacheQ}
                  onChange={e => setCacheQ(Number(e.target.value))}>
                  <option value={1}>1</option><option value={2}>2</option><option value={3}>3</option>
                </select>
              </div>
              <Button variant="secondary" size="sm"
                onClick={() => recalcularCache.mutate({ ano: cacheAno, quadrimestre: cacheQ })}
                disabled={recalcularCache.isPending}>
                <RefreshCw className={cn("h-3 w-3", recalcularCache.isPending && "animate-spin")} />
                {recalcularCache.isPending ? "Recalculando…" : "Recalcular período"}
              </Button>
              <Button variant="secondary" size="sm"
                onClick={() => invalidarCache.mutate({ ano: cacheAno, quadrimestre: cacheQ })}
                disabled={invalidarCache.isPending}>
                <Trash2 className="h-3 w-3" /> Invalidar período
              </Button>
              <Button variant="secondary" size="sm"
                onClick={() => invalidarCache.mutate({})}
                disabled={invalidarCache.isPending}>
                <Trash2 className="h-3 w-3 text-red-500" /> Limpar tudo
              </Button>
            </div>
          }
        />
        <CardBody className="p-0">
          {entradas.length === 0 ? (
            <div className="p-6 text-center text-slate-400 text-sm">
              Nenhuma entrada em cache. O cache será criado automaticamente na próxima consulta aos indicadores.
            </div>
          ) : (
            <table className="w-full text-sm">
              <thead className="bg-slate-50 text-left">
                <tr>
                  <th className="px-4 py-2 font-medium">Chave</th>
                  <th className="px-4 py-2 font-medium">Calculado em</th>
                  <th className="px-4 py-2 font-medium">Expira em</th>
                  <th className="px-4 py-2 font-medium">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {entradas.map((e: any) => (
                  <tr key={e.chave} className={e.expirado ? "opacity-50" : ""}>
                    <td className="px-4 py-2 font-mono text-xs">{e.chave}</td>
                    <td className="px-4 py-2 text-xs text-slate-600">{e.calculado_em}</td>
                    <td className="px-4 py-2 text-xs text-slate-600">
                      {e.expirado ? "—" : `${e.expira_em_horas}h`}
                    </td>
                    <td className="px-4 py-2">
                      <span className={cn(
                        "inline-block px-2 py-0.5 rounded-full text-xs font-medium",
                        e.expirado ? "bg-red-100 text-red-700" : "bg-green-100 text-green-700"
                      )}>
                        {e.expirado ? "Expirado" : "Válido"}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardBody>
      </Card>

      <Card>
        <CardHeader
          title={<span className="inline-flex items-center gap-2"><Database className="h-4 w-4"/> Views materializadas</span>}
          subtitle="Cache persistente no PostgreSQL para acelerar consultas frequentes"
          right={
            <div className="flex gap-2">
              {!mvs.data?.existe && (
                <Button variant="secondary" size="sm" onClick={() => criarMvs.mutate()} disabled={criarMvs.isPending}>
                  Criar views
                </Button>
              )}
              {mvs.data?.existe && (
                <Button variant="secondary" size="sm" onClick={() => refreshMvs.mutate()} disabled={refreshMvs.isPending}>
                  <RefreshCw className={cn("h-3 w-3", refreshMvs.isPending && "animate-spin")} /> Atualizar agora
                </Button>
              )}
            </div>
          }
        />
        <CardBody className="p-0">
          {!mvs.data?.existe && (
            <div className="p-6 text-center text-slate-400 text-sm">
              As views materializadas ainda não foram criadas. Clique em "Criar views" para começar.
            </div>
          )}
          {mvs.data?.existe && (
            <table className="w-full text-sm">
              <thead className="bg-slate-50 text-left">
                <tr>
                  <th className="px-4 py-2 font-medium">View</th>
                  <th className="px-4 py-2 font-medium">Linhas (aprox.)</th>
                  <th className="px-4 py-2 font-medium">Tamanho</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {mvs.data.views.map((v: any) => (
                  <tr key={v.nome}>
                    <td className="px-4 py-2 font-mono">{v.nome}</td>
                    <td className="px-4 py-2 tabular-nums">{new Intl.NumberFormat("pt-BR").format(v.linhas_aprox)}</td>
                    <td className="px-4 py-2 text-xs text-slate-500">{v.tamanho}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardBody>
      </Card>
    </div>
  );
}

function cn(...xs: any[]) { return xs.filter(Boolean).join(" "); }
