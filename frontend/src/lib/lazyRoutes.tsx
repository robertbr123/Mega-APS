import { lazy, type ComponentType, type LazyExoticComponent } from "react";

type AnyComp = ComponentType<any>;
type Preloadable<T extends AnyComp> = LazyExoticComponent<T> & {
  preload: () => Promise<{ default: T }>;
};

function lazyWithPreload<T extends AnyComp>(factory: () => Promise<{ default: T }>): Preloadable<T> {
  const C = lazy(factory) as Preloadable<T>;
  C.preload = factory;
  return C;
}

export const Dashboard = lazyWithPreload(() => import("@/pages/Dashboard"));
export const ComponentePage = lazyWithPreload(() => import("@/pages/ComponentePage"));
export const IndicadorDetalhe = lazyWithPreload(() => import("@/pages/IndicadorDetalhe"));
export const BPA = lazyWithPreload(() => import("@/pages/BPA"));
export const Cadastro = lazyWithPreload(() => import("@/pages/Cadastro"));
export const PacienteBusca = lazyWithPreload(() => import("@/pages/PacienteBusca"));
export const PacienteFicha = lazyWithPreload(() => import("@/pages/PacienteFicha"));
export const PSE = lazyWithPreload(() => import("@/pages/PSE"));
export const Territorio = lazyWithPreload(() => import("@/pages/Territorio"));
export const MapaVisitas = lazyWithPreload(() => import("@/pages/MapaVisitas"));
export const Recalls = lazyWithPreload(() => import("@/pages/Recalls"));
export const Configuracoes = lazyWithPreload(() => import("@/pages/Configuracoes"));
export const Medicamentos = lazyWithPreload(() => import("@/pages/Medicamentos"));
export const Nutricao = lazyWithPreload(() => import("@/pages/Nutricao"));
export const EncaminhamentosPage = lazyWithPreload(() => import("@/pages/Encaminhamentos"));
export const Idoso = lazyWithPreload(() => import("@/pages/Idoso"));
export const Financeiro = lazyWithPreload(() => import("@/pages/Financeiro"));
export const BolsaFamilia = lazyWithPreload(() => import("@/pages/BolsaFamilia"));
export const AtencaoDomiciliar = lazyWithPreload(() => import("@/pages/AtencaoDomiciliar"));
export const Vulnerabilidade = lazyWithPreload(() => import("@/pages/Vulnerabilidade"));
export const Usuarios = lazyWithPreload(() => import("@/pages/Usuarios"));
export const Perfis = lazyWithPreload(() => import("@/pages/Perfis"));
export const BemVindo = lazyWithPreload(() => import("@/pages/BemVindo"));
export const LicencaBloqueada = lazyWithPreload(() => import("@/pages/LicencaBloqueada"));
export const TrialEsgotado = lazyWithPreload(() => import("@/pages/TrialEsgotado"));
export const AguardandoAprovacao = lazyWithPreload(() => import("@/pages/AguardandoAprovacao"));
export const OfflineBloqueado = lazyWithPreload(() => import("@/pages/OfflineBloqueado"));
export const Login = lazyWithPreload(() => import("@/pages/Login"));
export const PrimeiroAcesso = lazyWithPreload(() => import("@/pages/PrimeiroAcesso"));
export const PrimeiroUsuario = lazyWithPreload(() => import("@/pages/PrimeiroUsuario"));
export const PainelMonitor = lazyWithPreload(() => import("@/pages/PainelMonitor"));

const preloadMap: Array<{ test: (path: string) => boolean; run: () => Promise<any> }> = [
  { test: (p) => p === "/" || p.startsWith("/dashboard"), run: Dashboard.preload },
  { test: (p) => p.startsWith("/comp/"), run: ComponentePage.preload },
  { test: (p) => p.startsWith("/indicador/") || p.startsWith("/isf/"), run: IndicadorDetalhe.preload },
  { test: (p) => p.startsWith("/bpa"), run: BPA.preload },
  { test: (p) => p.startsWith("/cadastro"), run: Cadastro.preload },
  { test: (p) => p.startsWith("/pacientes/"), run: PacienteFicha.preload },
  { test: (p) => p.startsWith("/pacientes"), run: PacienteBusca.preload },
  { test: (p) => p.startsWith("/pse"), run: PSE.preload },
  { test: (p) => p.startsWith("/territorio"), run: Territorio.preload },
  { test: (p) => p.startsWith("/mapa"), run: MapaVisitas.preload },
  { test: (p) => p.startsWith("/recalls"), run: Recalls.preload },
  { test: (p) => p.startsWith("/medicamentos"), run: Medicamentos.preload },
  { test: (p) => p.startsWith("/nutricao"), run: Nutricao.preload },
  { test: (p) => p.startsWith("/encaminhamentos"), run: EncaminhamentosPage.preload },
  { test: (p) => p.startsWith("/idoso"), run: Idoso.preload },
  { test: (p) => p.startsWith("/financeiro"), run: Financeiro.preload },
  { test: (p) => p.startsWith("/bolsa-familia"), run: BolsaFamilia.preload },
  { test: (p) => p.startsWith("/atencao-domiciliar"), run: AtencaoDomiciliar.preload },
  { test: (p) => p.startsWith("/vulnerabilidade"), run: Vulnerabilidade.preload },
  { test: (p) => p.startsWith("/usuarios/perfis"), run: Perfis.preload },
  { test: (p) => p.startsWith("/usuarios"), run: Usuarios.preload },
  { test: (p) => p.startsWith("/configuracoes"), run: Configuracoes.preload },
  { test: (p) => p.startsWith("/login"), run: Login.preload },
  { test: (p) => p.startsWith("/primeiro-acesso"), run: PrimeiroAcesso.preload },
  { test: (p) => p.startsWith("/primeiro-usuario"), run: PrimeiroUsuario.preload },
  { test: (p) => p.startsWith("/painel"), run: PainelMonitor.preload },
];

export function preloadRoute(path: string) {
  const hit = preloadMap.find((x) => x.test(path));
  hit?.run().catch(() => {});
}

export function preloadIdleCommons() {
  [
    Dashboard.preload,
    ComponentePage.preload,
    IndicadorDetalhe.preload,
    PacienteBusca.preload,
    Recalls.preload,
  ].forEach((f) => f().catch(() => {}));
}
