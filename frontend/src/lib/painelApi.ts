/* Cliente API exclusivo do painel (modo kiosk).
   Usa localStorage 'painel.token' como Bearer.
   Token também pode chegar via ?t=<jwt> na URL e é movido pra storage. */

const KEY = "painel.token";

export function getPainelToken(): string | null {
  return localStorage.getItem(KEY);
}

export function setPainelToken(t: string): void {
  localStorage.setItem(KEY, t);
}

export function clearPainelToken(): void {
  localStorage.removeItem(KEY);
}

/** Lê ?t=<jwt> da URL, salva no storage e remove da barra de endereços. */
export function captureTokenFromUrl(): void {
  const u = new URL(window.location.href);
  const t = u.searchParams.get("t");
  if (t) {
    setPainelToken(t);
    u.searchParams.delete("t");
    window.history.replaceState({}, "", u.toString());
  }
}

async function get<T>(path: string, withAuth = true): Promise<T> {
  const headers: Record<string, string> = {};
  if (withAuth) {
    const t = getPainelToken();
    if (t) headers["Authorization"] = `Bearer ${t}`;
  }
  const r = await fetch(`/api${path}`, { headers });
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
  return r.json();
}

export type PainelConfig = {
  titulo: string;
  subtitulo: string;
  logo_url: string | null;
  tema_cor: string;
  tema_cor2: string;
  som_ativo: boolean;
  rotacao_ms: number;
};

export type ResumoComponente = {
  componente: string;
  qt: number;
  atingidos: number;
  media: number;
  nota: number;
};

export type Resumo = {
  ano: number;
  quadrimestre: number;
  calculado_em: string;
  isf_final: number;
  isf_anterior: number;
  delta_isf: number;
  qt_indicadores: number;
  atingidos: number;
  pct_atingidos: number;
  componentes: ResumoComponente[];
  periodo_anterior: { ano: number; quadrimestre: number; atingidos: number; total: number };
};

export type IndicadorPainel = {
  codigo: string;
  nome: string;
  componente: string;
  valor: number;
  meta: number;
  invertido: boolean;
  atingiu_meta: boolean;
  nota: number;
  numerador: number;
  denominador: number;
};

export type RankingItem = {
  posicao: number;
  cnes: string;
  no_unidade_saude: string;
  qt_indicadores: number;
  atingiu_qt: number;
  nota_media: number;
};

export type Alerta = {
  chave: string;
  nivel: "critico" | "alto" | "medio" | string;
  titulo: string;
  valor: number;
  acao: string;
  link: string;
};

export type VisitasHoje = {
  hoje: number;
  sete_dias: number;
  trinta_dias: number;
  acs_ativos_hoje: number;
};

export type CadastroResumo = {
  cidadaos: number;
  gestantes: number;
  hipertensos: number;
  diabeticos: number;
};

export type BpaMes = {
  mes: string;
  totais: { atendimentos_medicos: number; atendimentos_odonto: number; visitas_acs: number; total: number };
  hoje:   { atendimentos_medicos: number; atendimentos_odonto: number; visitas_acs: number };
  serie:  { dia: string; fai: number; fao: number; fvd: number }[];
  top_procedimentos: { proced: string; qt: number }[];
  top_ubs: { ubs: string; qt: number }[];
};

export type MapaHoje = {
  total: number;
  pontos: { lat: number; lon: number; ubs: string | null }[];
  top_ubs: { ubs: string; qt: number }[];
};

export type TendenciaPonto = {
  ano: number;
  quadrimestre: number;
  label: string;
  isf_final: number;
  atingidos: number;
  total: number;
  pct_atingidos: number;
};

export const painelApi = {
  configPublica: () => get<PainelConfig>("/painel/config-publica", false),
  resumo:        (a: number, q: number) => get<Resumo>(`/painel/resumo/${a}/${q}`),
  indicadores:   (a: number, q: number) => get<{ ano: number; quadrimestre: number; indicadores: IndicadorPainel[] }>(`/painel/indicadores/${a}/${q}`),
  rankingUbs:    (a: number, q: number, lim = 10) => get<{ ranking: RankingItem[]; total: number }>(`/painel/ranking-ubs/${a}/${q}?limite=${lim}`),
  alertas:       () => get<{ alertas: Alerta[] }>("/painel/alertas"),
  visitasHoje:   () => get<VisitasHoje>("/painel/visitas-hoje"),
  cadastroResumo:() => get<CadastroResumo>("/painel/cadastro-resumo"),
  mapaHoje:      () => get<MapaHoje>("/painel/mapa-hoje"),
  bpaMes:        () => get<BpaMes>("/painel/bpa-mes"),
  tendencia:     (a: number, q: number) => get<{ serie: TendenciaPonto[] }>(`/painel/tendencia/${a}/${q}`),
  municipio:     () => get<{ ibge: string; nome: string; populacao: number }>("/municipio", false),
};
