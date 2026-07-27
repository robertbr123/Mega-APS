const BASE = "/api";
const DEFAULT_TIMEOUT_MS = 15_000;
const DEFAULT_RETRIES = 2;

// Callback global invocado quando qualquer chamada recebe 402 (licenca invalida)
// Preenchido pelo LicencaGuard em App.tsx
export let on402: (() => void) | null = null;
export function set402Handler(fn: () => void) { on402 = fn; }

type RequestOpts = {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
  headers?: Record<string, string>;
  timeoutMs?: number;
  retries?: number;
};

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

function shouldRetry(method: string, status?: number, err?: unknown): boolean {
  const m = method.toUpperCase();
  const idempotent = m === "GET" || m === "HEAD";
  if (!idempotent) return false;
  if (status != null) return [408, 425, 429, 500, 502, 503, 504].includes(status);
  return !!err;
}

async function readError(res: Response): Promise<string> {
  try {
    const j = await res.json();
    return j?.detail || j?.message || `${res.status} ${res.statusText}`;
  } catch {
    try {
      const t = await res.text();
      return t || `${res.status} ${res.statusText}`;
    } catch {
      return `${res.status} ${res.statusText}`;
    }
  }
}

async function requestJSON<T>(path: string, opts: RequestOpts = {}): Promise<T> {
  const method = opts.method ?? "GET";
  const retries = opts.retries ?? DEFAULT_RETRIES;
  let lastError: unknown;

  for (let attempt = 0; attempt <= retries; attempt++) {
    const controller = new AbortController();
    const timeoutMs = opts.timeoutMs ?? DEFAULT_TIMEOUT_MS;
    const timer = window.setTimeout(() => controller.abort(), timeoutMs);
    try {
      const isJsonBody = opts.body != null && !(opts.body instanceof URLSearchParams) && typeof opts.body !== "string";
      const res = await fetch(`${BASE}${path}`, {
        method,
        headers: {
          ...(isJsonBody ? { "Content-Type": "application/json" } : {}),
          ...(opts.headers ?? {}),
        },
        body: opts.body == null ? undefined : (isJsonBody ? JSON.stringify(opts.body) : (opts.body as BodyInit)),
        signal: controller.signal,
      });

      if (res.status === 402) on402?.();

      if (!res.ok) {
        if (attempt < retries && shouldRetry(method, res.status)) {
          const backoff = (300 * (2 ** attempt)) + Math.floor(Math.random() * 250);
          await sleep(backoff);
          continue;
        }
        const httpErr: any = new Error(`${await readError(res)} — ${path}`);
        httpErr.status = res.status;
        throw httpErr;
      }

      return await res.json();
    } catch (err: any) {
      lastError = err;
      const aborted = err?.name === "AbortError";
      const status = typeof err?.status === "number" ? err.status : undefined;
      if (attempt < retries && shouldRetry(method, status, status == null ? err : undefined)) {
        const backoff = (300 * (2 ** attempt)) + Math.floor(Math.random() * 250);
        await sleep(backoff);
        continue;
      }
      if (aborted) throw new Error(`Tempo esgotado (${timeoutMs}ms) — ${path}`);
      throw err;
    } finally {
      window.clearTimeout(timer);
    }
  }

  throw (lastError instanceof Error ? lastError : new Error(`Falha na requisição — ${path}`));
}

function getJSON<T>(path: string): Promise<T> {
  return requestJSON<T>(path, { method: "GET" });
}

export type Municipio = { ibge: string; nome: string; populacao: number };

export type Indicador = {
  codigo: string;
  nome: string;
  ano: number;
  quadrimestre: number;
  componente: string;
  bloco: string;
  numerador: number;
  denominador: number;
  valor: number;
  meta: number;
  atingiu_meta: boolean;
  nota_tecnica: string;
  calculado_em: string;
  // Modelo vigente (SIAPS) — ausentes/neutros no bloco ISF (legado)
  modelo?: "LEGADO" | "VIGENTE";
  conceito?: "" | "OTIMO" | "BOM" | "SUFICIENTE" | "REGULAR";
  conceito_label?: string;
  conceito_valor?: number;
  escore?: number;
};

export type Componente = {
  nome: string;
  codigos: string[];
  modelo?: "LEGADO" | "VIGENTE";
};

// Agregado do componente no modelo vigente (SIAPS).
//  - QUALIDADE/SAUDE_BUCAL/EMULTI: nota 0–10 (Σ conceito·peso / Σ peso).
//  - VINCULO: escore CVAT 0–10 (Cadastro + Acompanhamento).
export type AgregadoVigente = {
  tipo: "QUALIDADE" | "CVAT";
  conceito?: "" | "OTIMO" | "BOM" | "SUFICIENTE" | "REGULAR";
  conceito_label?: string;
  nota?: number;                    // tipo QUALIDADE
  escore?: number;                  // tipo CVAT
  escore_cadastro?: number;         // tipo CVAT
  escore_acompanhamento?: number;   // tipo CVAT
  ambito?: "municipio";             // CVAT é sempre calculado por município
  erro?: string;
};

export type DetalheLinha = Record<string, any> & {
  no_cidadao?: string;
  nu_cns?: string;
  nu_cpf?: string;
  atingiu?: boolean;
};

export type Detalhe = {
  codigo: string;
  ano: number;
  quadrimestre: number;
  filtro: string;
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  escopo: { equipe_ine?: string; cnes?: string; microarea?: string };
  linhas: DetalheLinha[];
};

export type DetalheFiltros = {
  equipes: { nu_ine: string; no_equipe: string; qt: number }[];
  unidades: { nu_cnes: string; no_unidade_saude: string; qt: number }[];
};

export type PacienteLinha = {
  id: number;
  no_cidadao: string | null;
  no_social_cidadao: string | null;
  nu_cns: string | null;
  nu_cpf: string | null;
  dt_nascimento: string | null;
  ds_sexo: string | null;
  no_unidade_saude: string | null;
  no_equipe: string | null;
  st_faleceu: number | null;
};

export type PacientePerfil = PacienteLinha & {
  nu_cnes: string | null;
  nu_ine: string | null;
  nu_telefone_celular: string | null;
  ds_identidade_genero: string | null;
  atendimentos: any[];
  condicoes: any[];
  exames: any[];
  procedimentos: any[];
  vacinas: any[];
  visitas: any[];
  gestacao: any[];
};

export const api = {
  municipio: () => getJSON<Municipio>("/municipio"),
  health: () => getJSON<{ status: string; db: string }>("/health"),

  componentes: () => getJSON<Record<string, Componente>>("/componentes"),

  listarComponente: (componente: string, ano: number, q: number) =>
    getJSON<{ componente: string; nome: string; modelo?: "LEGADO" | "VIGENTE"; ano: number; quadrimestre: number; indicadores: Indicador[]; isf_final?: number; qt_indicadores?: number; vigente?: AgregadoVigente }>(
      `/indicadores/${componente}/${ano}/${q}`,
    ),
  obterIndicador: (codigo: string, ano: number, q: number) =>
    getJSON<Indicador>(`/indicadores/codigo/${codigo}/${ano}/${q}`),
  detalheIndicador: (codigo: string, ano: number, q: number, opts: {
    filtro?: string; q?: string; equipe_ine?: string; cnes?: string;
    page?: number; page_size?: number;
  } = {}) => {
    const p = new URLSearchParams();
    p.set("filtro", opts.filtro ?? "todos");
    if (opts.q) p.set("q", opts.q);
    if (opts.equipe_ine) p.set("equipe_ine", opts.equipe_ine);
    if (opts.cnes) p.set("cnes", opts.cnes);
    p.set("page", String(opts.page ?? 1));
    p.set("page_size", String(opts.page_size ?? 50));
    return getJSON<Detalhe>(`/indicadores/codigo/${codigo}/${ano}/${q}/detalhe?${p.toString()}`);
  },

  detalheFiltros: (codigo: string, ano: number, q: number) =>
    getJSON<DetalheFiltros>(`/indicadores/codigo/${codigo}/${ano}/${q}/filtros`),

  // ---- Perfis e permissões (admin) ----
  listarPerfis: () =>
    getJSON<{
      perfis: Array<{ role: string; nome: string; descricao: string; icone: string; cor: string; qt_permissoes: number; permissoes: string[] }>;
      permissoes: Array<{ grupo: string; codigo: string; nome: string; roles: string[]; roles_default: string[] }>;
      usuarios_por_perfil: Record<string, number>;
    }>("/auth/perfis"),

  salvarPermissoesPerfil: (role: string, codigos_enabled: Record<string, boolean>) =>
    requestJSON(`/auth/perfis/${role}/permissoes`, {
      method: "PUT",
      body: { codigos_enabled },
      retries: 0,
    }),

  resetPermissoesPerfil: (role: string) =>
    requestJSON(`/auth/perfis/${role}/reset`, { method: "POST", retries: 0 }),

  excluirUsuario: (uid: number) =>
    requestJSON(`/auth/users/${uid}`, { method: "DELETE", retries: 0 }),

  completarOnboard: () =>
    requestJSON("/auth/me/onboard", { method: "POST", retries: 0 }),

  // compat antiga
  listarISF: (ano: number, q: number) =>
    getJSON<{ ano: number; quadrimestre: number; indicadores: Indicador[]; isf_final?: number; qt_indicadores?: number }>(
      `/indicadores/isf/${ano}/${q}`,
    ),
  obterISF: (ano: number, q: number, codigo: string) =>
    getJSON<Indicador>(`/indicadores/isf/${ano}/${q}/${codigo}`),
  detalheISF: (ano: number, q: number, codigo: string, filtro: string = "todos") =>
    getJSON<Detalhe>(`/indicadores/isf/${ano}/${q}/${codigo}/detalhe?filtro=${filtro}`),

  bpaProfissionais: (ini: string, fim: string) =>
    getJSON<{ ini: string; fim: string; total: number; linhas: any[] }>(
      `/bpa/profissionais?ini=${ini}&fim=${fim}`,
    ),
  bpaProcedimentos: (ini: string, fim: string) =>
    getJSON<{ ini: string; fim: string; total: number; linhas: any[] }>(
      `/bpa/procedimentos?ini=${ini}&fim=${fim}`,
    ),
  bpaUnidades: (ini: string, fim: string) =>
    getJSON<{ ini: string; fim: string; total: number; linhas: any[] }>(
      `/bpa/unidades?ini=${ini}&fim=${fim}`,
    ),

  cadResumo: () => getJSON<any>("/cadastro/resumo"),
  cadDupCPF: (lim = 100) => getJSON<{ total: number; linhas: any[] }>(`/cadastro/duplicidades/cpf?limite=${lim}`),
  cadDupCNS: (lim = 100) => getJSON<{ total: number; linhas: any[] }>(`/cadastro/duplicidades/cns?limite=${lim}`),
  cadEquipes: () => getJSON<{ total: number; linhas: any[] }>("/cadastro/equipes"),
  cadSemAtendimento: (meses = 12, limite = 200) =>
    getJSON<{ meses: number; total: number; linhas: any[] }>(
      `/cadastro/sem-atendimento?meses=${meses}&limite=${limite}`,
    ),

  pacBuscar: (q: string, lim = 30) =>
    getJSON<{ total: number; linhas: PacienteLinha[] }>(
      `/pacientes/buscar?q=${encodeURIComponent(q)}&limite=${lim}`,
    ),
  pacPerfil: (id: number) => getJSON<PacientePerfil>(`/pacientes/${id}`),
};
