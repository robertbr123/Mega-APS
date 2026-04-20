import { useEffect, useMemo, useRef, useState } from "react";
import { MapContainer, TileLayer, CircleMarker, Popup, LayersControl, Tooltip, useMap } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import type { Map as LMap } from "leaflet";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { fmtDate, fmtInt, formatCNS, cn } from "@/lib/utils";
import { Users, MapPin, Calendar, ExternalLink, Filter, Building2 } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

// Paleta para diferenciar ACS no mapa
const CORES = [
  "#2b6cb0", "#dc2626", "#059669", "#7c3aed", "#ea580c",
  "#0891b2", "#db2777", "#4d7c0f", "#b45309", "#475569",
];
function corPorChave(key: string): string {
  let h = 0; for (let i = 0; i < key.length; i++) h = (h * 31 + key.charCodeAt(i)) | 0;
  return CORES[Math.abs(h) % CORES.length];
}

// Recentraliza o mapa quando os pontos mudam — sem remount.
// Usa uma chave derivada dos pontos para só refit quando realmente mudar.
function AjustarMapa({ pontos }: { pontos: any[] }) {
  const map = useMap();
  const chave = useMemo(
    () => pontos.length + "|" + (pontos[0]?.lat ?? "") + "|" + (pontos[pontos.length - 1]?.lat ?? ""),
    [pontos],
  );
  useEffect(() => {
    const t = setTimeout(() => map.invalidateSize(), 50);
    return () => clearTimeout(t);
  }, [map]);
  useEffect(() => {
    if (!pontos.length) return;
    const coords = pontos.filter(p => p.lat && p.lon).map(p => [p.lat, p.lon] as [number, number]);
    if (!coords.length) return;
    try { map.fitBounds(coords, { padding: [40, 40], maxZoom: 15 }); } catch {}
  }, [chave, map]);
  return null;
}

export default function MapaVisitas() {
  const hoje = new Date();
  const defIni = new Date(hoje.getTime() - 30 * 24 * 60 * 60 * 1000).toISOString().slice(0, 10);
  const defFim = hoje.toISOString().slice(0, 10);
  const [ini, setIni] = useState(defIni);
  const [fim, setFim] = useState(defFim);
  const [cnes, setCnes] = useState("");
  const [acs, setAcs] = useState("");
  const [microarea, setMicroarea] = useState("");
  const [limite, setLimite] = useState(2000);

  const ubsList = useQuery({
    queryKey: ["ubs-geo", ini, fim],
    queryFn: () => get<any>(`/territorio/ubs-geo?ini=${ini}&fim=${fim}`),
  });

  const acsList = useQuery({
    queryKey: ["acs-geo", ini, fim, cnes],
    queryFn: () => {
      const p = new URLSearchParams({ ini, fim });
      if (cnes) p.set("cnes", cnes);
      return get<any>(`/territorio/acs-geo?${p.toString()}`);
    },
  });

  const visitas = useQuery({
    queryKey: ["mapa", ini, fim, cnes, acs, microarea, limite],
    queryFn: () => {
      const p = new URLSearchParams({ ini, fim, limite: String(limite) });
      if (cnes) p.set("cnes", cnes);
      if (acs) p.set("acs", acs);
      if (microarea) p.set("microarea", microarea);
      return get<any>(`/territorio/visitas-geo?${p.toString()}`);
    },
  });

  const pontos = visitas.data?.pontos ?? [];

  // Centro automático na média dos pontos
  const centro = useMemo<[number, number]>(() => {
    if (!pontos.length) return [-7.05, -71.69]; // Ipixuna/AM fallback
    let lat = 0, lon = 0, n = 0;
    for (const p of pontos) {
      if (p.lat && p.lon) { lat += p.lat; lon += p.lon; n++; }
    }
    return n ? [lat / n, lon / n] : [-7.05, -71.69];
  }, [pontos]);

  // Agrupa ACS únicos para legenda
  const acsUnicos = useMemo(() => {
    const m = new Map<string, number>();
    for (const p of pontos) {
      const k = p.acs || "—";
      m.set(k, (m.get(k) || 0) + 1);
    }
    return Array.from(m.entries()).sort((a, b) => b[1] - a[1]);
  }, [pontos]);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold">Mapa de Visitas Domiciliares</h1>
        <p className="text-sm text-slate-500">Rastreamento geográfico das visitas registradas pelo e-SUS Território (GPS do ACS).</p>
      </div>

      {/* Filtros */}
      <Card>
        <CardHeader title={<span className="flex items-center gap-2"><Filter className="h-4 w-4"/> Filtros</span>} />
        <CardBody>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
            <div>
              <label className="text-xs text-slate-600 flex items-center gap-1"><Calendar className="h-3 w-3"/> De</label>
              <Input type="date" value={ini} onChange={(e) => setIni(e.target.value)} />
            </div>
            <div>
              <label className="text-xs text-slate-600 flex items-center gap-1"><Calendar className="h-3 w-3"/> Até</label>
              <Input type="date" value={fim} onChange={(e) => setFim(e.target.value)} />
            </div>
            <div className="col-span-2">
              <label className="text-xs text-slate-600 flex items-center gap-1"><Building2 className="h-3 w-3"/> UBS</label>
              <select value={cnes}
                onChange={(e) => { setCnes(e.target.value); setAcs(""); }}
                className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm">
                <option value="">Todas as UBS ({ubsList.data?.total ?? 0})</option>
                {(ubsList.data?.linhas ?? []).map((u: any) => (
                  <option key={u.nu_cnes} value={u.nu_cnes}>
                    {u.no_unidade_saude} — {u.qt_visitas}v · {u.qt_acs} ACS
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-xs text-slate-600 flex items-center gap-1"><Users className="h-3 w-3"/> ACS</label>
              <select value={acs} onChange={(e) => setAcs(e.target.value)}
                className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm">
                <option value="">Todos ({acsList.data?.total ?? 0})</option>
                {(acsList.data?.linhas ?? []).map((a: any) => (
                  <option key={a.acs} value={a.acs}>{a.acs} ({a.qt})</option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-xs text-slate-600 flex items-center gap-1"><MapPin className="h-3 w-3"/> Microárea</label>
              <Input value={microarea} onChange={(e) => setMicroarea(e.target.value)} placeholder="ex: 01" />
            </div>
            <div>
              <label className="text-xs text-slate-600">Limite de pontos</label>
              <select value={limite} onChange={(e) => setLimite(Number(e.target.value))}
                className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm">
                <option value={500}>500</option>
                <option value={2000}>2.000</option>
                <option value={5000}>5.000</option>
                <option value={10000}>10.000</option>
              </select>
            </div>
          </div>
          {(cnes || acs || microarea) && (
            <div className="mt-2 flex items-center gap-2 text-xs">
              <span className="text-slate-500">Filtros ativos:</span>
              {cnes && (
                <Badge variant="info">
                  UBS: {ubsList.data?.linhas?.find((u: any) => u.nu_cnes === cnes)?.no_unidade_saude ?? cnes}
                </Badge>
              )}
              {acs && <Badge variant="info">ACS: {acs}</Badge>}
              {microarea && <Badge variant="info">MA: {microarea}</Badge>}
              <button onClick={() => { setCnes(""); setAcs(""); setMicroarea(""); }}
                className="text-rose-600 hover:underline">limpar</button>
            </div>
          )}
        </CardBody>
      </Card>

      {/* Estatísticas */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        <Card><CardBody>
          <div className="text-xs text-slate-500">Visitas no mapa</div>
          <div className="text-2xl font-semibold">{fmtInt(visitas.data?.total_visitas ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Cidadãos distintos</div>
          <div className="text-2xl font-semibold">{fmtInt(visitas.data?.total_cidadaos ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">ACS em campo</div>
          <div className="text-2xl font-semibold">{fmtInt(visitas.data?.total_acs ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">UBS</div>
          <div className="text-2xl font-semibold">{fmtInt(visitas.data?.total_ubs ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Período</div>
          <div className="text-sm font-medium">{fmtDate(ini)} → {fmtDate(fim)}</div>
        </CardBody></Card>
      </div>

      {/* Mapa */}
      <Card className="overflow-hidden">
        <div style={{ height: 640, width: "100%" }}>
          <MapContainer
            center={centro}
            zoom={13}
            style={{ height: "100%", width: "100%" }}
            scrollWheelZoom
          >
            <AjustarMapa pontos={pontos} />
            <LayersControl position="topright">
              <LayersControl.BaseLayer name="OpenStreetMap" checked>
                <TileLayer attribution='&copy; OpenStreetMap'
                  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
              </LayersControl.BaseLayer>
              <LayersControl.BaseLayer name="Satélite (Esri)">
                <TileLayer attribution='Esri'
                  url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}" />
              </LayersControl.BaseLayer>
            </LayersControl>
            {pontos.map((p: any, i: number) => {
              if (!p.lat || !p.lon) return null;
              const cor = corPorChave(p.acs || "—");
              return (
                <CircleMarker key={i} center={[p.lat, p.lon]} radius={6}
                              pathOptions={{ color: cor, fillColor: cor, fillOpacity: 0.7, weight: 1 }}>
                  <Tooltip direction="top" offset={[0, -6]}>
                    <div className="text-xs">
                      <div className="font-semibold">{p.no_cidadao || "—"}</div>
                      <div>{p.acs} · MA {p.microarea}</div>
                      <div>{fmtDate(p.data)}</div>
                    </div>
                  </Tooltip>
                  <Popup>
                    <div className="text-sm min-w-[220px]">
                      <div className="font-semibold">{p.no_cidadao || "Cidadão sem nome"}</div>
                      {p.nu_cns && <div className="text-xs text-slate-500 tabular-nums">CNS {formatCNS(p.nu_cns)}</div>}
                      <hr className="my-1" />
                      <div className="text-xs"><b>Data:</b> {fmtDate(p.data)}</div>
                      <div className="text-xs"><b>ACS:</b> {p.acs}</div>
                      <div className="text-xs"><b>UBS:</b> {p.no_unidade_saude || "—"}</div>
                      <div className="text-xs"><b>Equipe:</b> {p.no_equipe}</div>
                      <div className="text-xs"><b>Microárea:</b> {p.microarea}</div>
                      <div className="text-[10px] text-slate-400 mt-1 tabular-nums">
                        {p.lat?.toFixed(6)}, {p.lon?.toFixed(6)}
                      </div>
                      {p.cidadao_id && (
                        <Link to={`/pacientes/${p.cidadao_id}`}
                          className="mt-2 inline-flex items-center gap-1 text-xs text-brand-700 hover:underline">
                          Abrir prontuário <ExternalLink className="h-3 w-3" />
                        </Link>
                      )}
                    </div>
                  </Popup>
                </CircleMarker>
              );
            })}
          </MapContainer>
        </div>
      </Card>

      {/* Legenda de ACS */}
      {acsUnicos.length > 0 && (
        <Card>
          <CardHeader title={`Legenda — ${acsUnicos.length} ACS no período`} />
          <CardBody>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
              {acsUnicos.map(([nome, qt]) => (
                <div key={nome} className={cn("flex items-center gap-2 p-2 rounded border border-slate-200 hover:bg-slate-50 cursor-pointer",
                       acs === nome && "bg-brand-50 border-brand-300")}
                     onClick={() => setAcs(acs === nome ? "" : nome)}>
                  <span className="h-4 w-4 rounded-full shrink-0" style={{ background: corPorChave(nome) }} />
                  <div className="flex-1 min-w-0">
                    <div className="text-sm truncate">{nome}</div>
                    <div className="text-xs text-slate-500">{fmtInt(qt)} visita{qt !== 1 ? "s" : ""}</div>
                  </div>
                  {acs === nome && <Badge variant="info">filtro</Badge>}
                </div>
              ))}
            </div>
          </CardBody>
        </Card>
      )}
    </div>
  );
}
