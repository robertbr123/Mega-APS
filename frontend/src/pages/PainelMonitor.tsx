import { useEffect, useMemo, useRef, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ResponsiveContainer, LineChart, Line, BarChart, Bar, Legend,
  XAxis, YAxis, Tooltip, CartesianGrid, ReferenceLine,
  RadialBarChart, RadialBar, PolarAngleAxis,
} from "recharts";
import {
  Activity, Heart, Smile, UsersRound, Link2, AlertTriangle, TrendingUp, TrendingDown,
  CheckCircle2, MapPin, Trophy, Medal, Volume2, VolumeX, Wifi, WifiOff,
  Stethoscope, Sun, Moon,
} from "lucide-react";
import { MapContainer, TileLayer, CircleMarker, Tooltip as LTooltip } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import {
  painelApi, captureTokenFromUrl, getPainelToken,
  type PainelConfig, type Resumo, type RankingItem, type Alerta,
  type VisitasHoje, type CadastroResumo, type TendenciaPonto, type MapaHoje, type BpaMes,
} from "@/lib/painelApi";
import { tocar, unlockSom } from "@/lib/painelSom";
import { fmtInt, fmtPct } from "@/lib/utils";

/* ───────────────────── Período atual ───────────────────── */
function periodoAtual(): { ano: number; q: number } {
  const d = new Date();
  const m = d.getMonth() + 1;
  const q = m <= 4 ? 1 : m <= 8 ? 2 : 3;
  return { ano: d.getFullYear(), q };
}

const ICONS: Record<string, any> = {
  ISF: Activity, QUALIDADE: Heart, SAUDE_BUCAL: Smile,
  EMULTI: UsersRound, VINCULO: Link2,
};
const NOMES: Record<string, string> = {
  ISF: "ISF · Previne Brasil",
  QUALIDADE: "Qualidade eSF/eAP",
  SAUDE_BUCAL: "Saúde Bucal",
  EMULTI: "eMulti",
  VINCULO: "Vínculo Territorial",
};

/* ───────────────────── Hook util — rotação de cenas ───────────────────── */
function useRotacao(qtCenas: number, intervalMs: number) {
  const [idx, setIdx] = useState(0);
  useEffect(() => {
    if (!qtCenas) return;
    const t = setInterval(() => setIdx(i => (i + 1) % qtCenas), intervalMs);
    return () => clearInterval(t);
  }, [qtCenas, intervalMs]);
  return [idx, setIdx] as const;
}

/* ───────────────────── Tema (auto: 18h–6h escuro) ───────────────────── */
type Tema = "auto" | "claro" | "escuro";
function useTema(modo: Tema): "claro" | "escuro" {
  const [, force] = useState(0);
  useEffect(() => {
    const t = setInterval(() => force(x => x + 1), 60_000);
    return () => clearInterval(t);
  }, []);
  if (modo === "claro") return "claro";
  if (modo === "escuro") return "escuro";
  const h = new Date().getHours();
  return (h >= 18 || h < 6) ? "escuro" : "claro";
}

/* ───────────────────── SSE — eventos do servidor ───────────────────── */
function useEventosSse(onEvento: (tipo: string) => void, ativo: boolean) {
  useEffect(() => {
    if (!ativo) return;
    const t = getPainelToken();
    const url = `/api/painel/eventos${t ? `?t=${encodeURIComponent(t)}` : ""}`;
    const es = new EventSource(url);
    const handler = (tipo: string) => () => onEvento(tipo);
    ["indicadores", "alertas", "visitas", "bpa"].forEach(tipo => es.addEventListener(tipo, handler(tipo)));
    es.onerror = () => { /* EventSource reconecta sozinho */ };
    return () => es.close();
  }, [ativo, onEvento]);
}

/* ───────────────────── Relógio ao vivo ───────────────────── */
function useRelogio(): string {
  const [agora, setAgora] = useState(() => new Date());
  useEffect(() => {
    const t = setInterval(() => setAgora(new Date()), 1000);
    return () => clearInterval(t);
  }, []);
  return agora.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

/* ───────────────────── Header ───────────────────── */
function Header({ cfg, municipio, online }: { cfg?: PainelConfig; municipio?: string; online: boolean }) {
  const hora = useRelogio();
  const hoje = new Date().toLocaleDateString("pt-BR", { weekday: "long", day: "2-digit", month: "long", year: "numeric" });
  return (
    <header
      className="painel-drift flex items-center gap-6 px-10 py-6 border-b-4"
      style={{ borderColor: cfg?.tema_cor || "#005f3a" }}
    >
      {cfg?.logo_url ? (
        <img src={cfg.logo_url} alt="logo" className="h-20 w-auto object-contain" />
      ) : (
        <div
          className="h-20 w-20 rounded-2xl flex items-center justify-center text-white text-3xl font-bold"
          style={{ background: cfg?.tema_cor || "#005f3a" }}
        >
          {(municipio || "M").charAt(0)}
        </div>
      )}
      <div className="flex-1 min-w-0">
        <h1 className="text-4xl font-bold tracking-tight truncate" style={{ color: cfg?.tema_cor || "#005f3a" }}>
          {cfg?.titulo || "Atenção Primária à Saúde"}
        </h1>
        <p className="text-xl text-slate-600 mt-1 truncate">{cfg?.subtitulo || "Central de Monitoramento"}</p>
      </div>
      <div className="text-right">
        <div className="text-5xl font-mono font-semibold painel-num-tabular" style={{ color: cfg?.tema_cor2 || "#0066b3" }}>
          {hora}
        </div>
        <div className="text-base text-slate-500 capitalize">{hoje}</div>
        <div className="mt-1 inline-flex items-center gap-1 text-xs">
          {online
            ? <><Wifi className="h-3 w-3 text-emerald-600" /> <span className="text-emerald-700">on-line</span></>
            : <><WifiOff className="h-3 w-3 text-rose-600" /> <span className="text-rose-700">sem conexão</span></>}
        </div>
      </div>
    </header>
  );
}

/* ───────────────────── Componentes auxiliares ───────────────────── */
function Card({ children, className = "" }: any) {
  return <div className={`bg-white rounded-2xl shadow-sm border border-slate-200 ${className}`}>{children}</div>;
}

function KpiBig({ icon: Icon, label, value, sub, cor }: any) {
  return (
    <div className="flex items-center gap-5">
      <div className="h-20 w-20 rounded-2xl flex items-center justify-center" style={{ background: `${cor}15`, color: cor }}>
        <Icon className="h-10 w-10" />
      </div>
      <div>
        <div className="text-base text-slate-500 uppercase tracking-wider">{label}</div>
        <div className="text-6xl font-bold painel-num-tabular leading-none mt-1" style={{ color: cor }}>{value}</div>
        {sub && <div className="text-sm text-slate-500 mt-1">{sub}</div>}
      </div>
    </div>
  );
}

function Gauge({ valor, meta, invertido = false, cor }: { valor: number; meta: number; invertido?: boolean; cor: string }) {
  const pct = Math.max(0, Math.min(100, valor));
  const atingiu = invertido ? valor <= meta : valor >= meta;
  const fill = atingiu ? cor : valor >= meta * 0.7 ? "#f59e0b" : "#dc2626";
  return (
    <div className="relative h-40 w-40">
      <ResponsiveContainer>
        <RadialBarChart cx="50%" cy="50%" innerRadius="70%" outerRadius="100%" startAngle={90} endAngle={-270} data={[{ v: pct }]}>
          <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
          <RadialBar dataKey="v" cornerRadius={10} fill={fill} background={{ fill: "#f1f5f9" }} />
        </RadialBarChart>
      </ResponsiveContainer>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <div className="text-3xl font-bold painel-num-tabular" style={{ color: fill }}>{valor.toFixed(1)}%</div>
        <div className="text-xs text-slate-500">meta {meta}%</div>
      </div>
    </div>
  );
}

/* ───────────────────── Cena 1 — KPIs gerais ───────────────────── */
function CenaResumo({ resumo, cad, visitas, cfg }: {
  resumo?: Resumo; cad?: CadastroResumo; visitas?: VisitasHoje; cfg?: PainelConfig;
}) {
  const cor = cfg?.tema_cor || "#005f3a";
  const cor2 = cfg?.tema_cor2 || "#0066b3";
  const delta = resumo?.delta_isf ?? 0;
  const isf = resumo?.isf_final ?? 0;
  const corNota = isf >= 7 ? "#10b981" : isf >= 5 ? "#f59e0b" : "#dc2626";
  return (
    <div className="painel-fade-in grid grid-cols-12 gap-6 p-10 h-full">
      {/* HERO — Nota ISF do quadrimestre, dominante */}
      <Card className="col-span-5 p-8 flex flex-col items-center justify-center relative overflow-hidden"
        style={{ background: `linear-gradient(135deg, ${cor}08 0%, ${cor2}10 100%)` }}>
        <div className="absolute top-4 right-4 text-xs uppercase tracking-widest font-bold text-slate-400">
          ISF · Previne Brasil
        </div>
        <div className="text-base text-slate-500 uppercase tracking-wider mb-2">
          Nota final do quadrimestre {resumo?.ano}/Q{resumo?.quadrimestre}
        </div>
        <div className="painel-pulse rounded-full p-2">
          <div className="painel-num-tabular font-extrabold leading-none" style={{ color: corNota, fontSize: "12rem" }}>
            {isf.toFixed(2)}
          </div>
        </div>
        <div className="text-2xl text-slate-500 mt-1">de 10,00</div>
        <div className={`mt-4 inline-flex items-center gap-2 px-4 py-2 rounded-full text-lg font-bold painel-num-tabular ${delta >= 0 ? "bg-emerald-100 text-emerald-700" : "bg-rose-100 text-rose-700"}`}>
          {delta >= 0 ? <TrendingUp className="h-5 w-5" /> : <TrendingDown className="h-5 w-5" />}
          {delta >= 0 ? "+" : ""}{delta.toFixed(2)}
          <span className="text-sm font-normal opacity-80">vs. {resumo?.periodo_anterior?.ano}/Q{resumo?.periodo_anterior?.quadrimestre}</span>
        </div>
      </Card>

      {/* KPIs secundários, lado direito */}
      <div className="col-span-7 grid grid-cols-2 grid-rows-2 gap-5">
        <Card className="p-5"><KpiBig icon={CheckCircle2} cor={cor}
          label="Metas atingidas"
          value={`${resumo?.atingidos ?? 0}/${resumo?.qt_indicadores ?? 0}`}
          sub={`${fmtPct(resumo?.pct_atingidos ?? 0, 0)} dos indicadores`} /></Card>
        <Card className="p-5"><KpiBig icon={UsersRound} cor="#7c3aed"
          label="Cidadãos cadastrados"
          value={fmtInt(cad?.cidadaos)}
          sub={`${fmtInt(cad?.gestantes)} gestantes ativas`} /></Card>
        <Card className="p-5"><KpiBig icon={MapPin} cor="#ea580c"
          label="Visitas ACS"
          value={fmtInt(visitas?.hoje)}
          sub={`${fmtInt(visitas?.acs_ativos_hoje)} ACS ativos · ${fmtInt(visitas?.trinta_dias)} em 30 dias`} /></Card>
        <Card className="p-5"><KpiBig icon={Heart} cor="#dc2626"
          label="Hipertensos · Diabéticos"
          value={`${fmtInt(cad?.hipertensos)} · ${fmtInt(cad?.diabeticos)}`}
          sub="em acompanhamento" /></Card>
      </div>

      {/* Componentes — gauges */}
      <div className="col-span-12 grid grid-cols-5 gap-5">
        {(resumo?.componentes ?? []).map((c) => {
          const Ic = ICONS[c.componente] || Activity;
          const valor = c.media || 0;
          return (
            <Card key={c.componente} className="p-4 flex flex-col items-center painel-fade-in">
              <div className="flex items-center gap-2 mb-2">
                <Ic className="h-5 w-5" style={{ color: cor }} />
                <span className="text-sm font-semibold text-slate-700 truncate">{NOMES[c.componente] || c.componente}</span>
              </div>
              <Gauge valor={valor} meta={70} cor={cor} />
              <div className="mt-2 text-xs text-slate-600">
                <span className="font-bold painel-num-tabular" style={{ color: cor }}>{c.atingidos}</span>
                <span className="text-slate-400">/{c.qt}</span>
                <span className="text-slate-500"> na meta · </span>
                <span className="painel-num-tabular text-slate-500">nota {c.nota.toFixed(2)}</span>
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
}

/* ───────────────────── Cena 2 — Ranking UBS ───────────────────── */
function CenaRanking({ ranking, cfg }: { ranking?: RankingItem[]; cfg?: PainelConfig }) {
  const cor = cfg?.tema_cor || "#005f3a";
  const max = Math.max(...(ranking ?? []).map(r => r.nota_media), 10);
  return (
    <div className="painel-fade-in p-10 h-full overflow-hidden">
      <Card className="p-8 h-full">
        <div className="flex items-center gap-3 mb-6">
          <Trophy className="h-9 w-9" style={{ color: cor }} />
          <h2 className="text-3xl font-bold text-slate-800">Ranking de UBS — nota média de qualidade</h2>
        </div>
        <div className="space-y-3">
          {(ranking ?? []).slice(0, 10).map((r, i) => {
            const w = (r.nota_media / max) * 100;
            const med = i === 0 ? "#fbbf24" : i === 1 ? "#94a3b8" : i === 2 ? "#a16207" : "#cbd5e1";
            const Ico = i < 3 ? (i === 0 ? Trophy : Medal) : null;
            return (
              <div key={r.cnes} className="flex items-center gap-4">
                <div className="w-14 flex justify-center">
                  {Ico
                    ? <div className="h-12 w-12 rounded-full flex items-center justify-center" style={{ background: `${med}25` }}>
                        <Ico className="h-7 w-7" style={{ color: med }} />
                      </div>
                    : <div className="text-2xl font-semibold text-slate-400 painel-num-tabular">{r.posicao}</div>}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="text-xl font-semibold text-slate-800 truncate">{r.no_unidade_saude}</div>
                  <div className="mt-2 h-8 bg-slate-100 rounded-full overflow-hidden relative">
                    <div className="painel-bar h-full rounded-full" style={{ background: cor, ["--w" as any]: `${w}%`, width: `${w}%` }} />
                    <span className="absolute inset-0 flex items-center justify-end pr-4 text-base font-bold painel-num-tabular text-white mix-blend-difference">
                      {r.nota_media.toFixed(2)} / 10
                    </span>
                  </div>
                </div>
                <div className="w-32 text-right">
                  <div className="text-2xl font-bold painel-num-tabular" style={{ color: cor }}>{r.atingiu_qt}</div>
                  <div className="text-xs text-slate-500">metas / {r.qt_indicadores}</div>
                </div>
              </div>
            );
          })}
          {(!ranking || ranking.length === 0) && (
            <div className="text-center text-slate-400 py-20 text-xl">Aguardando dados de ranking...</div>
          )}
        </div>
      </Card>
    </div>
  );
}

/* ───────────────────── Cena 3 — Indicadores em destaque ───────────────────── */
function CenaIndicadores({ inds, cfg }: { inds?: any[]; cfg?: PainelConfig }) {
  const cor = cfg?.tema_cor || "#005f3a";
  const top = (inds ?? []).slice().sort((a, b) => (b.nota || 0) - (a.nota || 0)).slice(0, 8);
  return (
    <div className="painel-fade-in p-10 h-full grid grid-cols-4 gap-5 content-start">
      {top.map((i: any) => {
        const fill = i.atingiu_meta ? "#10b981" : i.valor >= i.meta * 0.7 ? "#f59e0b" : "#dc2626";
        return (
          <Card key={i.codigo} className="p-5 painel-fade-in">
            <div className="flex items-start justify-between gap-2">
              <div className="text-sm font-semibold text-slate-500">{i.codigo}</div>
              {i.atingiu_meta
                ? <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700 font-semibold">META</span>
                : <span className="text-xs px-2 py-0.5 rounded-full bg-amber-100 text-amber-700 font-semibold">A FAZER</span>}
            </div>
            <div className="text-base text-slate-700 mt-2 line-clamp-2 h-12">{i.nome}</div>
            <div className="mt-4 flex items-end gap-2">
              <span className="text-5xl font-bold painel-num-tabular" style={{ color: fill }}>
                {i.valor.toFixed(1)}
              </span>
              <span className="text-2xl text-slate-400 mb-1">%</span>
              <span className="ml-auto text-sm text-slate-500 painel-num-tabular">meta {i.meta}%</span>
            </div>
            <div className="mt-3 h-2 bg-slate-100 rounded-full overflow-hidden">
              <div className="painel-bar h-full" style={{ background: fill, ["--w" as any]: `${Math.min(100, i.valor)}%`, width: `${Math.min(100, i.valor)}%` }} />
            </div>
            <div className="mt-2 text-xs text-slate-500 painel-num-tabular">
              {fmtInt(i.numerador)} / {fmtInt(i.denominador)}
            </div>
          </Card>
        );
      })}
      {top.length === 0 && (
        <div className="col-span-4 text-center text-slate-400 py-20 text-xl">Aguardando indicadores...</div>
      )}
    </div>
  );
}

/* ───────────────────── Cena 4 — Alertas críticos ───────────────────── */
function CenaAlertas({ alertas, cfg }: { alertas?: Alerta[]; cfg?: PainelConfig }) {
  const cor = cfg?.tema_cor || "#005f3a";
  const ordenado = (alertas ?? []).slice().sort((a, b) =>
    ({ critico: 0, alto: 1, medio: 2 } as any)[a.nivel] - ({ critico: 0, alto: 1, medio: 2 } as any)[b.nivel],
  );
  return (
    <div className="painel-fade-in p-10 h-full grid grid-cols-3 gap-5 content-start">
      <div className="col-span-3 flex items-center gap-3 mb-2">
        <AlertTriangle className="h-9 w-9 text-amber-600" />
        <h2 className="text-3xl font-bold text-slate-800">Pendências críticas — busca ativa</h2>
      </div>
      {ordenado.map((a) => {
        const corBox =
          a.nivel === "critico" ? "border-rose-300 bg-rose-50"
          : a.nivel === "alto"  ? "border-amber-300 bg-amber-50"
          :                       "border-sky-300 bg-sky-50";
        const corNum =
          a.nivel === "critico" ? "#dc2626"
          : a.nivel === "alto"  ? "#d97706"
          :                       "#0284c7";
        return (
          <Card key={a.chave} className={`p-6 border-2 ${corBox} painel-fade-in`}>
            <div className="text-sm font-bold uppercase tracking-wider" style={{ color: corNum }}>
              {a.nivel === "critico" ? "⚠ Crítico" : a.nivel === "alto" ? "⚠ Alto" : "● Médio"}
            </div>
            <div className="text-lg text-slate-800 mt-2 font-semibold leading-snug h-12">{a.titulo}</div>
            <div className="text-7xl font-bold painel-num-tabular mt-3" style={{ color: corNum }}>
              {fmtInt(a.valor)}
            </div>
            <div className="text-sm text-slate-600 mt-3 italic">{a.acao}</div>
          </Card>
        );
      })}
      {ordenado.length === 0 && (
        <div className="col-span-3 text-center text-slate-400 py-20 text-xl">Sem alertas críticos no momento.</div>
      )}
    </div>
  );
}

/* ───────────────────── Cena 5 — Tendência ───────────────────── */
function CenaTendencia({ serie, cfg }: { serie?: TendenciaPonto[]; cfg?: PainelConfig }) {
  const cor = cfg?.tema_cor || "#005f3a";
  const cor2 = cfg?.tema_cor2 || "#0066b3";
  const data = (serie ?? []).map(p => ({ ...p, isf: p.isf_final, atingidos: p.atingidos }));
  return (
    <div className="painel-fade-in p-10 h-full grid grid-cols-12 gap-6">
      <Card className="col-span-8 p-8">
        <div className="flex items-center gap-3 mb-6">
          <TrendingUp className="h-9 w-9" style={{ color: cor }} />
          <h2 className="text-3xl font-bold text-slate-800">Tendência — últimos 4 quadrimestres</h2>
        </div>
        <div className="h-[70%]">
          <ResponsiveContainer>
            <LineChart data={data} margin={{ top: 20, right: 30, bottom: 10, left: 10 }}>
              <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" />
              <XAxis dataKey="label" tick={{ fill: "#475569", fontSize: 16 }} />
              <YAxis domain={[0, 10]} tick={{ fill: "#475569", fontSize: 16 }} />
              <Tooltip />
              <ReferenceLine y={7} stroke="#94a3b8" strokeDasharray="4 4" label={{ value: "meta nota 7", fill: "#64748b", fontSize: 12 }} />
              <Line type="monotone" dataKey="isf" name="ISF" stroke={cor} strokeWidth={4} dot={{ r: 6, fill: cor }} activeDot={{ r: 9 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </Card>
      <div className="col-span-4 grid grid-rows-4 gap-4">
        {data.slice(-4).map((p, i) => (
          <Card key={i} className="p-5 flex items-center gap-4 painel-fade-in">
            <div className="text-base text-slate-500 w-20 painel-num-tabular">{p.label}</div>
            <div className="flex-1">
              <div className="text-3xl font-bold painel-num-tabular" style={{ color: cor }}>{p.isf_final.toFixed(2)}</div>
              <div className="text-xs text-slate-500">{p.atingidos}/{p.total} metas · {fmtPct(p.pct_atingidos, 0)}</div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}

/* ───────────────────── Cena 6 — Mapa de visitas hoje ───────────────────── */
function CenaMapa({ mapa, cfg }: { mapa?: MapaHoje; cfg?: PainelConfig }) {
  const cor = cfg?.tema_cor || "#005f3a";
  const cor2 = cfg?.tema_cor2 || "#0066b3";
  const pontos = mapa?.pontos ?? [];
  // Centro: média dos pontos, fallback Brasil-centro
  const center: [number, number] = useMemo(() => {
    if (pontos.length === 0) return [-15.78, -47.93];
    const lat = pontos.reduce((s, p) => s + (p.lat || 0), 0) / pontos.length;
    const lon = pontos.reduce((s, p) => s + (p.lon || 0), 0) / pontos.length;
    return [lat, lon];
  }, [pontos]);

  return (
    <div className="painel-fade-in p-10 h-full grid grid-cols-12 gap-6">
      <Card className="col-span-8 p-2 overflow-hidden">
        <div className="flex items-center gap-3 px-6 py-3">
          <MapPin className="h-7 w-7" style={{ color: cor }} />
          <h2 className="text-2xl font-bold text-slate-800">Visitas ACS — em tempo real (hoje)</h2>
          <span className="ml-auto text-base font-semibold painel-num-tabular px-3 py-1 rounded-full text-white" style={{ background: cor }}>
            {fmtInt(mapa?.total ?? 0)} visitas
          </span>
        </div>
        <div className="h-[calc(100%-60px)] rounded-xl overflow-hidden">
          {pontos.length > 0 ? (
            <MapContainer center={center} zoom={13} scrollWheelZoom={false} dragging={false} zoomControl={false} attributionControl={false} style={{ height: "100%", width: "100%" }}>
              <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
              {pontos.map((p, i) => (
                <CircleMarker key={i} center={[p.lat, p.lon]} radius={8} pathOptions={{ color: cor, fillColor: cor, fillOpacity: 0.6, weight: 1 }}>
                  <LTooltip>{p.ubs || "—"}</LTooltip>
                </CircleMarker>
              ))}
            </MapContainer>
          ) : (
            <div className="h-full flex items-center justify-center text-slate-400 text-xl">
              Nenhuma visita com geolocalização registrada hoje.
            </div>
          )}
        </div>
      </Card>
      <div className="col-span-4 grid grid-rows-6 gap-3">
        <Card className="row-span-1 p-5 flex items-center gap-4">
          <div className="h-14 w-14 rounded-xl flex items-center justify-center" style={{ background: `${cor}15`, color: cor }}>
            <MapPin className="h-7 w-7" />
          </div>
          <div>
            <div className="text-xs uppercase tracking-wider text-slate-500">UBS atuando hoje</div>
            <div className="text-3xl font-bold painel-num-tabular" style={{ color: cor }}>{mapa?.top_ubs.length ?? 0}</div>
          </div>
        </Card>
        <div className="row-span-5 space-y-2 overflow-hidden">
          <div className="text-sm font-semibold text-slate-600 px-1">Top UBS por visitas hoje</div>
          {(mapa?.top_ubs ?? []).map((u, i) => {
            const max = Math.max(...(mapa?.top_ubs ?? []).map(x => x.qt), 1);
            const w = (u.qt / max) * 100;
            return (
              <Card key={i} className="p-3 painel-fade-in">
                <div className="flex items-center gap-2">
                  <span className="text-base font-semibold text-slate-700 truncate flex-1">{u.ubs}</span>
                  <span className="text-2xl font-bold painel-num-tabular" style={{ color: cor2 }}>{fmtInt(u.qt)}</span>
                </div>
                <div className="mt-2 h-2 bg-slate-100 rounded-full overflow-hidden">
                  <div className="painel-bar h-full" style={{ background: cor2, ["--w" as any]: `${w}%`, width: `${w}%` }} />
                </div>
              </Card>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* ───────────────────── Cena 7 — Produção BPA do mês ───────────────────── */
function CenaBpa({ bpa, cfg }: { bpa?: BpaMes; cfg?: PainelConfig }) {
  const cor = cfg?.tema_cor || "#005f3a";
  const cor2 = cfg?.tema_cor2 || "#0066b3";
  const data = (bpa?.serie ?? []).map(p => ({
    dia: p.dia.slice(8, 10),  // só dia do mês
    Médico: p.fai, Odonto: p.fao, ACS: p.fvd,
  }));
  return (
    <div className="painel-fade-in p-10 h-full grid grid-cols-12 gap-6">
      <div className="col-span-12 grid grid-cols-4 gap-5">
        <Card className="p-6"><KpiBig icon={Stethoscope} cor={cor}
          label="Atendimentos no mês"
          value={fmtInt(bpa?.totais?.total)}
          sub={`Hoje: ${fmtInt((bpa?.hoje?.atendimentos_medicos || 0) + (bpa?.hoje?.atendimentos_odonto || 0) + (bpa?.hoje?.visitas_acs || 0))}`} /></Card>
        <Card className="p-6"><KpiBig icon={Activity} cor="#0ea5e9"
          label="Atend. médicos"
          value={fmtInt(bpa?.totais?.atendimentos_medicos)}
          sub={`Hoje: ${fmtInt(bpa?.hoje?.atendimentos_medicos)}`} /></Card>
        <Card className="p-6"><KpiBig icon={Smile} cor="#f59e0b"
          label="Atend. odonto"
          value={fmtInt(bpa?.totais?.atendimentos_odonto)}
          sub={`Hoje: ${fmtInt(bpa?.hoje?.atendimentos_odonto)}`} /></Card>
        <Card className="p-6"><KpiBig icon={MapPin} cor="#7c3aed"
          label="Visitas ACS"
          value={fmtInt(bpa?.totais?.visitas_acs)}
          sub={`Hoje: ${fmtInt(bpa?.hoje?.visitas_acs)}`} /></Card>
      </div>

      <Card className="col-span-8 p-6">
        <h3 className="text-xl font-semibold text-slate-800 mb-3">Produção dia-a-dia</h3>
        <div className="h-[80%]">
          <ResponsiveContainer>
            <BarChart data={data} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
              <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" />
              <XAxis dataKey="dia" tick={{ fill: "#475569", fontSize: 14 }} />
              <YAxis tick={{ fill: "#475569", fontSize: 14 }} />
              <Tooltip />
              <Legend wrapperStyle={{ fontSize: 14 }} />
              <Bar dataKey="Médico" stackId="a" fill="#0ea5e9" />
              <Bar dataKey="Odonto" stackId="a" fill="#f59e0b" />
              <Bar dataKey="ACS"    stackId="a" fill="#7c3aed" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Card>

      <div className="col-span-4 space-y-3 overflow-hidden">
        <h3 className="text-base font-semibold text-slate-700">Top procedimentos</h3>
        {(bpa?.top_procedimentos ?? []).slice(0, 6).map((p, i) => {
          const max = Math.max(...(bpa?.top_procedimentos ?? []).map(x => x.qt), 1);
          const w = (p.qt / max) * 100;
          return (
            <Card key={i} className="p-3 painel-fade-in">
              <div className="flex items-center gap-2">
                <span className="text-sm font-semibold text-slate-700 truncate flex-1" title={p.proced}>{p.proced}</span>
                <span className="text-xl font-bold painel-num-tabular" style={{ color: cor }}>{fmtInt(p.qt)}</span>
              </div>
              <div className="mt-2 h-2 bg-slate-100 rounded-full overflow-hidden">
                <div className="painel-bar h-full" style={{ background: cor2, ["--w" as any]: `${w}%`, width: `${w}%` }} />
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
}

/* ───────────────────── Ticker (rodapé) ───────────────────── */
function Ticker({ alertas, cfg }: { alertas?: Alerta[]; cfg?: PainelConfig }) {
  const cor = cfg?.tema_cor || "#005f3a";
  const itens = (alertas ?? []).filter(a => a.valor > 0).slice(0, 8);
  if (itens.length === 0) return null;
  return (
    <div className="bg-slate-900 text-white px-6 py-3 overflow-hidden">
      <div className="painel-ticker text-xl">
        {itens.map((a, i) => (
          <span key={i} className="mr-16">
            <span className="font-bold mr-2" style={{ color: cor === "#005f3a" ? "#86efac" : cor }}>●</span>
            {a.titulo}: <b className="painel-num-tabular">{fmtInt(a.valor)}</b>
            <span className="text-slate-400"> · </span>
          </span>
        ))}
      </div>
    </div>
  );
}

/* ───────────────────── Indicadores de cena (bullets) ───────────────────── */
function CenaIndicator({ qt, atual, cor }: { qt: number; atual: number; cor: string }) {
  return (
    <div className="absolute top-3 left-1/2 -translate-x-1/2 flex gap-2 z-10">
      {Array.from({ length: qt }).map((_, i) => (
        <div key={i} className="h-1.5 w-10 rounded-full transition-all"
          style={{ background: i === atual ? cor : "#cbd5e1", opacity: i === atual ? 1 : 0.6 }} />
      ))}
    </div>
  );
}

/* ───────────────────── Página ───────────────────── */
export default function PainelMonitor() {
  // Captura ?t=<jwt> da URL e move pra storage (uma única vez)
  useEffect(() => { captureTokenFromUrl(); }, []);

  const temToken = !!getPainelToken();
  const qc = useQueryClient();
  const [mutado, setMutado] = useState<boolean>(() => localStorage.getItem("painel.mute") === "1");
  const [temaModo, setTemaModo] = useState<Tema>(() => (localStorage.getItem("painel.tema") as Tema) || "auto");
  const tema = useTema(temaModo);
  const { ano, q } = periodoAtual();

  const cfgQ      = useQuery({ queryKey: ["painel.cfg"],     queryFn: () => painelApi.configPublica(), refetchInterval: 5 * 60 * 1000 });
  const munQ      = useQuery({ queryKey: ["painel.mun"],     queryFn: () => painelApi.municipio(),     staleTime: 60 * 60 * 1000 });
  const resumoQ   = useQuery({ queryKey: ["painel.resumo"],  queryFn: () => painelApi.resumo(ano, q),  refetchInterval: 60_000, enabled: temToken });
  const indsQ     = useQuery({ queryKey: ["painel.inds"],    queryFn: () => painelApi.indicadores(ano, q), refetchInterval: 60_000, enabled: temToken });
  const rankQ     = useQuery({ queryKey: ["painel.rank"],    queryFn: () => painelApi.rankingUbs(ano, q, 10), refetchInterval: 5 * 60_000, enabled: temToken });
  const alertasQ  = useQuery({ queryKey: ["painel.alert"],   queryFn: () => painelApi.alertas(),       refetchInterval: 2 * 60_000, enabled: temToken });
  const visQ      = useQuery({ queryKey: ["painel.vis"],     queryFn: () => painelApi.visitasHoje(),   refetchInterval: 60_000, enabled: temToken });
  const cadQ      = useQuery({ queryKey: ["painel.cad"],     queryFn: () => painelApi.cadastroResumo(),refetchInterval: 10 * 60_000, enabled: temToken });
  const tendQ     = useQuery({ queryKey: ["painel.tend"],    queryFn: () => painelApi.tendencia(ano, q),refetchInterval: 30 * 60_000, enabled: temToken });
  const mapaQ     = useQuery({ queryKey: ["painel.mapa"],    queryFn: () => painelApi.mapaHoje(),       refetchInterval: 2 * 60_000, enabled: temToken });
  const bpaQ      = useQuery({ queryKey: ["painel.bpa"],     queryFn: () => painelApi.bpaMes(),         refetchInterval: 5 * 60_000, enabled: temToken });

  /* SSE: invalida queries específicas quando o servidor empurra evento */
  useEventosSse((tipo) => {
    if (tipo === "indicadores") {
      qc.invalidateQueries({ queryKey: ["painel.resumo"] });
      qc.invalidateQueries({ queryKey: ["painel.inds"] });
      qc.invalidateQueries({ queryKey: ["painel.rank"] });
      qc.invalidateQueries({ queryKey: ["painel.tend"] });
    }
    if (tipo === "alertas") qc.invalidateQueries({ queryKey: ["painel.alert"] });
    if (tipo === "visitas") {
      qc.invalidateQueries({ queryKey: ["painel.vis"] });
      qc.invalidateQueries({ queryKey: ["painel.mapa"] });
    }
    if (tipo === "bpa") qc.invalidateQueries({ queryKey: ["painel.bpa"] });
  }, temToken);

  const cfg = cfgQ.data;
  const intervalo = cfg?.rotacao_ms || 15_000;

  // 7 cenas (resumo, ranking, indicadores, alertas, tendência, mapa, BPA)
  const [cenaIdx] = useRotacao(7, intervalo);

  /* --- Som: detectar transições importantes --- */
  const ultIsfRef = useRef<number | null>(null);
  const ultAtingRef = useRef<number | null>(null);
  useEffect(() => {
    const isf = resumoQ.data?.isf_final;
    if (isf == null) return;
    const ant = ultIsfRef.current;
    if (ant != null && isf - ant >= 0.30) tocar("positivo", `isf-up-${Math.round(isf * 10)}`, mutado);
    if (ant != null && ant - isf >= 0.30) tocar("alerta",   `isf-dn-${Math.round(isf * 10)}`, mutado);
    ultIsfRef.current = isf;
  }, [resumoQ.data?.isf_final, mutado]);

  useEffect(() => {
    const at = resumoQ.data?.atingidos;
    if (at == null) return;
    const ant = ultAtingRef.current;
    if (ant != null && at > ant) tocar("positivo", `atingiu-${at}`, mutado);
    ultAtingRef.current = at;
  }, [resumoQ.data?.atingidos, mutado]);

  // Críticos: o pior alerta acima de 50 toca beep crítico (com throttle de 10min)
  useEffect(() => {
    const a = alertasQ.data?.alertas?.find(x => x.nivel === "critico" && x.valor > 50);
    if (a) tocar("critico", `crit-${a.chave}`, mutado);
  }, [alertasQ.data?.alertas, mutado]);

  /* --- Toggle som --- */
  const onToggleMute = async () => {
    if (mutado) await unlockSom();
    const novo = !mutado;
    setMutado(novo);
    localStorage.setItem("painel.mute", novo ? "1" : "0");
  };

  const cor = cfg?.tema_cor || "#005f3a";
  const online = !resumoQ.isError;

  /* --- Sem token: tela explicativa --- */
  if (!temToken) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-8">
        <div className="max-w-xl bg-white rounded-2xl shadow-lg border border-slate-200 p-10 text-center">
          <div className="h-20 w-20 rounded-2xl mx-auto mb-6 flex items-center justify-center text-white text-3xl font-bold"
               style={{ background: cor }}>⚕</div>
          <h1 className="text-2xl font-bold text-slate-800">Painel de Monitoramento</h1>
          <p className="text-slate-600 mt-3">
            Esta tela precisa de um link de acesso gerado pelo administrador.
          </p>
          <p className="text-sm text-slate-500 mt-4">
            Em <b>Configurações → Painel de Monitoramento</b>, gere o link kiosk e cole no navegador desta TV.
          </p>
        </div>
      </div>
    );
  }

  const proxTema: Tema = temaModo === "auto" ? "claro" : temaModo === "claro" ? "escuro" : "auto";
  const labelTema = temaModo === "auto" ? "Auto" : temaModo === "claro" ? "Claro" : "Escuro";

  return (
    <div data-painel-tema={tema} className="min-h-screen bg-slate-50 flex flex-col transition-colors duration-700" style={{ ["--cor-painel" as any]: cor }}>
      <Header cfg={cfg} municipio={munQ.data?.nome} online={online} />

      <main className="flex-1 relative overflow-hidden">
        <CenaIndicator qt={7} atual={cenaIdx} cor={cor} />
        {cenaIdx === 0 && <CenaResumo  resumo={resumoQ.data} cad={cadQ.data} visitas={visQ.data} cfg={cfg} />}
        {cenaIdx === 1 && <CenaRanking ranking={rankQ.data?.ranking} cfg={cfg} />}
        {cenaIdx === 2 && <CenaIndicadores inds={indsQ.data?.indicadores} cfg={cfg} />}
        {cenaIdx === 3 && <CenaAlertas alertas={alertasQ.data?.alertas} cfg={cfg} />}
        {cenaIdx === 4 && <CenaTendencia serie={tendQ.data?.serie} cfg={cfg} />}
        {cenaIdx === 5 && <CenaMapa    mapa={mapaQ.data} cfg={cfg} />}
        {cenaIdx === 6 && <CenaBpa     bpa={bpaQ.data} cfg={cfg} />}
      </main>

      <Ticker alertas={alertasQ.data?.alertas} cfg={cfg} />

      {/* Botões flutuantes */}
      <div className="fixed bottom-6 right-6 flex gap-2">
        <button
          onClick={() => { localStorage.setItem("painel.tema", proxTema); setTemaModo(proxTema); }}
          className="h-14 px-4 rounded-full shadow-lg border border-slate-200 bg-white flex items-center gap-2 hover:bg-slate-50 transition"
          title={`Tema: ${labelTema} (clique para alternar)`}
        >
          {tema === "escuro" ? <Moon className="h-5 w-5" style={{ color: cor }} /> : <Sun className="h-5 w-5" style={{ color: cor }} />}
          <span className="text-xs font-semibold text-slate-600">{labelTema}</span>
        </button>
        <button
          onClick={onToggleMute}
          className="h-14 w-14 rounded-full shadow-lg border border-slate-200 bg-white flex items-center justify-center hover:bg-slate-50 transition"
          title={mutado ? "Ativar som" : "Silenciar"}
        >
          {mutado ? <VolumeX className="h-6 w-6 text-slate-500" /> : <Volume2 className="h-6 w-6" style={{ color: cor }} />}
        </button>
      </div>
    </div>
  );
}
