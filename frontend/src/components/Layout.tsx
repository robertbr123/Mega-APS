import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  LayoutDashboard, Activity, BarChart3, Users, Search, Heart,
  Smile, UsersRound, Link2, GraduationCap, MapPin, Shield, LogOut, ChevronDown, Map,
  Clock, Settings2, Pill, Apple, Share2, UserCircle, DollarSign,
  HandCoins, Home, ShieldAlert, ShieldCheck,
} from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { preloadRoute, preloadIdleCommons } from "@/lib/lazyRoutes";
import { usePeriodo } from "@/contexts/PeriodoContext";
import { useAuth } from "@/contexts/AuthContext";
import { cn } from "@/lib/utils";
import { useEffect, useState } from "react";
import NovidadesSiaps from "@/components/NovidadesSiaps";
import LicencaBanner from "./LicencaBanner";
import LicencaBadge from "./LicencaBadge";

type NavItem = { to: string; label: string; icon: any; roles?: string[] };

const nav: NavItem[] = [
  { to: "/",                   label: "Dashboard",         icon: LayoutDashboard },
  { to: "/comp/ISF",           label: "ISF · Previne",     icon: Activity },
  { to: "/comp/QUALIDADE",     label: "Qualidade eSF",     icon: Heart },
  { to: "/comp/SAUDE_BUCAL",   label: "Saúde Bucal",       icon: Smile },
  { to: "/comp/EMULTI",        label: "eMulti",            icon: UsersRound },
  { to: "/comp/VINCULO",       label: "Vínculo (CVAT)",    icon: Link2 },
  { to: "/pse",                label: "PSE · Escola",      icon: GraduationCap },
  { to: "/territorio",         label: "Território",        icon: MapPin },
  { to: "/mapa",               label: "Mapa de Visitas",   icon: Map },
  { to: "/recalls",            label: "Recalls",           icon: Clock },
  { to: "/medicamentos",       label: "Medicamentos",      icon: Pill },
  { to: "/nutricao",           label: "Nutrição / SISVAN", icon: Apple },
  { to: "/encaminhamentos",    label: "Encaminhamentos",   icon: Share2 },
  { to: "/idoso",              label: "Painel do Idoso",   icon: UserCircle },
  { to: "/financeiro",         label: "Financeiro",        icon: DollarSign },
  { to: "/bolsa-familia",      label: "Bolsa Família",     icon: HandCoins },
  { to: "/atencao-domiciliar", label: "Atenção Domiciliar",icon: Home },
  { to: "/vulnerabilidade",    label: "Vulnerabilidade",   icon: ShieldAlert },
  { to: "/bpa",                label: "Produção BPA",      icon: BarChart3 },
  { to: "/cadastro",           label: "Cadastro",          icon: Users },
  { to: "/pacientes",          label: "Pacientes",         icon: Search },
  { to: "/usuarios",           label: "Usuários",          icon: Shield,      roles: ["admin"] },
  { to: "/usuarios/perfis",    label: "Perfis · Permissões",icon: ShieldCheck, roles: ["admin"] },
  { to: "/configuracoes",      label: "Configurações",     icon: Settings2,   roles: ["admin"] },
];

export default function Layout() {
  const { data: mun } = useQuery({ queryKey: ["municipio"], queryFn: api.municipio });
  const { ano, quadrimestre, setAno, setQuadrimestre } = usePeriodo();
  const { user, logout } = useAuth();
  const router = useNavigate();
  const [busca, setBusca] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const ric = (window as any).requestIdleCallback as undefined | ((cb: () => void) => number);
    const cic = (window as any).cancelIdleCallback as undefined | ((id: number) => void);
    let idleId: number | null = null;
    let timerId: number | null = null;

    if (typeof ric === "function") {
      idleId = ric(() => preloadIdleCommons());
    } else {
      timerId = window.setTimeout(() => preloadIdleCommons(), 1200);
    }

    return () => {
      if (idleId != null && typeof cic === "function") cic(idleId);
      if (timerId != null) window.clearTimeout(timerId);
    };
  }, []);

  const visibleNav = nav.filter(i => !i.roles || i.roles.includes(user?.role ?? ""));

  return (
    <div className="h-screen flex overflow-hidden">
      <aside className="w-64 bg-gradient-to-b from-brand-900 to-brand-950 text-white flex flex-col h-screen sticky top-0">
        <div className="px-5 py-5 border-b border-white/10 shrink-0">
          <div className="flex items-center gap-2">
            <div className="h-9 w-9 rounded-lg bg-white/10 grid place-items-center">
              <Heart className="h-5 w-5" />
            </div>
            <div>
              <div className="font-semibold text-base leading-tight">Mega APS</div>
              <div className="text-xs text-white/60 leading-tight">Gestão da APS</div>
            </div>
          </div>
        </div>
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {visibleNav.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} end={to === "/"}
              onMouseEnter={() => preloadRoute(to)}
              onFocus={() => preloadRoute(to)}
              className={({ isActive }) => cn(
                "flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-colors",
                isActive ? "bg-white/15 text-white" : "text-white/70 hover:bg-white/10 hover:text-white",
              )}>
              <Icon className="h-4 w-4" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="p-4 border-t border-white/10 text-xs text-white/60 shrink-0 space-y-1.5">
          {mun ? (
            <>
              <div className="font-medium text-white/90">{mun.nome}</div>
              <div>IBGE {mun.ibge}</div>
              <div>{mun.populacao.toLocaleString("pt-BR")} hab.</div>
            </>
          ) : "..."}
          <LicencaBadge />
        </div>
      </aside>

      <div className="flex-1 flex flex-col h-screen overflow-hidden">
        <header className="bg-white border-b border-slate-200 px-6 py-3 flex items-center gap-4 shrink-0">
          <form onSubmit={(e) => {
            e.preventDefault();
            if (busca.trim()) router(`/pacientes?q=${encodeURIComponent(busca.trim())}`);
          }} className="flex-1 max-w-md relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
            <input value={busca} onChange={(e) => setBusca(e.target.value)}
              placeholder="Buscar paciente por nome, CNS ou CPF…"
              className="w-full pl-9 pr-3 py-1.5 text-sm bg-slate-50 border border-slate-200 rounded-md focus:outline-none focus:ring-2 focus:ring-brand-500 focus:bg-white" />
          </form>

          <div className="flex items-center gap-2 ml-auto">
            <label className="text-sm text-slate-500">Período:</label>
            <select value={ano} onChange={(e) => setAno(Number(e.target.value))}
              className="rounded-md border border-slate-300 bg-white px-2 py-1 text-sm">
              {[2024, 2025, 2026, 2027].map(a => <option key={a} value={a}>{a}</option>)}
            </select>
            <select value={quadrimestre} onChange={(e) => setQuadrimestre(Number(e.target.value) as 1 | 2 | 3)}
              className="rounded-md border border-slate-300 bg-white px-2 py-1 text-sm">
              <option value={1}>Q1 (jan-abr)</option>
              <option value={2}>Q2 (mai-ago)</option>
              <option value={3}>Q3 (set-dez)</option>
            </select>
          </div>

          {/* User menu — encostado à direita */}
          <div className="relative border-l border-slate-200 pl-3 ml-1">
            <button onClick={() => setMenuOpen(v => !v)}
              className="flex items-center gap-2 px-3 py-1.5 rounded-md hover:bg-slate-100 text-sm">
              <div className="h-7 w-7 rounded-full bg-brand-100 text-brand-700 grid place-items-center text-xs font-bold">
                {(user?.full_name || user?.username || "?").slice(0, 1).toUpperCase()}
              </div>
              <div className="text-left">
                <div className="font-medium">{user?.full_name || user?.username}</div>
                <div className="text-[10px] text-slate-500">{user?.role}</div>
              </div>
              <ChevronDown className="h-3 w-3 text-slate-400" />
            </button>
            {menuOpen && (
              <div className="absolute right-0 top-full mt-1 bg-white border border-slate-200 rounded-md shadow-lg w-44 z-10">
                <button onClick={() => { logout(); setMenuOpen(false); }}
                  className="w-full px-3 py-2 text-sm text-left hover:bg-slate-50 flex items-center gap-2 text-rose-600">
                  <LogOut className="h-4 w-4" /> Sair
                </button>
              </div>
            )}
          </div>
        </header>
        <LicencaBanner />
        <main className="flex-1 p-6 bg-slate-50 overflow-auto">
          <Outlet />
        </main>
      </div>
      <NovidadesSiaps />
    </div>
  );
}
