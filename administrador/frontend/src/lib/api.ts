const BASE = "/api";
const TOKEN_KEY = "admin.token";

export function setToken(t: string | null) {
  if (t) localStorage.setItem(TOKEN_KEY, t);
  else localStorage.removeItem(TOKEN_KEY);
}

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

async function req<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    ...((init.headers as Record<string, string>) || {}),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
  if (init.body && !(init.body instanceof URLSearchParams)) {
    headers["Content-Type"] = "application/json";
  }
  const r = await fetch(`${BASE}${path}`, { ...init, headers });
  if (r.status === 401) {
    setToken(null);
    if (!path.includes("/login")) window.location.href = "/login";
    throw new Error("Não autenticado");
  }
  if (!r.ok) {
    const d = await r.json().catch(() => ({}));
    throw new Error(d.detail || `${r.status} ${r.statusText}`);
  }
  return r.json();
}

export type Licenca = {
  id: number;
  ibge: string;
  cidade: string;
  uf: string | null;
  cliente_nome: string;
  email_contato: string | null;
  telefone: string | null;
  status: "ativa" | "suspensa" | "aguardando_aprovacao";
  trial: boolean;
  expira_em: string;
  modulos: string[];
  install_uuid: string | null;
  versao_cliente: string | null;
  ultimo_check: string | null;
  total_checks: number;
  observacoes: string | null;
  nome_secretario: string | null;
  responsavel_instalacao: string | null;
  criada_em: string;
  atualizada_em: string;
};

export type Metricas = {
  total: number;
  ativas: number;
  expiradas: number;
  trial: number;
  expirando_em_30_dias: number;
  checks_24h: number;
  novos_7dias: number;
};

export const api = {
  login: async (username: string, password: string) => {
    const body = new URLSearchParams({ username, password });
    const r = await req<{ access_token: string }>("/admin/login", { method: "POST", body });
    setToken(r.access_token);
    return r;
  },
  me: () => req<{ username: string }>("/admin/me"),
  logout: () => { setToken(null); window.location.href = "/login"; },
  metricas: () => req<Metricas>("/admin/metricas"),
  listarLicencas: (params: { status?: string; busca?: string; trial?: boolean } = {}) => {
    const q = new URLSearchParams();
    if (params.status) q.set("status", params.status);
    if (params.busca) q.set("busca", params.busca);
    if (params.trial !== undefined) q.set("trial", params.trial ? "true" : "false");
    const qs = q.toString();
    return req<Licenca[]>("/admin/licencas" + (qs ? "?" + qs : ""));
  },
  obterLicenca: (id: number) => req<Licenca>(`/admin/licencas/${id}`),
  criarLicenca: (data: Partial<Licenca>) =>
    req<Licenca>("/admin/licencas", { method: "POST", body: JSON.stringify(data) }),
  editarLicenca: (id: number, data: Partial<Licenca>) =>
    req<Licenca>(`/admin/licencas/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  excluirLicenca: (id: number) =>
    req<{ ok: boolean }>(`/admin/licencas/${id}`, { method: "DELETE" }),
  suspenderLicenca: (id: number) =>
    req<Licenca>(`/admin/licencas/${id}/suspender`, { method: "POST" }),
  reativarLicenca: (id: number) =>
    req<Licenca>(`/admin/licencas/${id}/reativar`, { method: "POST" }),
  obterConfig: () => req<Record<string, string>>("/admin/config"),
  salvarConfig: (data: Record<string, string>) =>
    req<Record<string, string>>("/admin/config", { method: "PUT", body: JSON.stringify(data) }),
};
