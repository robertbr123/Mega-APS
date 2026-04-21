import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { api } from "@/lib/api";
import { Home, Key, LogOut, ShieldCheck, Settings } from "lucide-react";

export default function Layout() {
  const nav = useNavigate();

  return (
    <div className="h-screen flex overflow-hidden">
      <aside className="w-56 bg-slate-900 text-slate-100 flex flex-col">
        <div className="p-4 border-b border-slate-800">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-6 w-6 text-brand-400" />
            <div>
              <div className="font-bold">Mega APS</div>
              <div className="text-xs text-slate-400">Administrador</div>
            </div>
          </div>
        </div>
        <nav className="flex-1 p-2 space-y-1 text-sm">
          <NavLink to="/" end className={({ isActive }) =>
            `flex items-center gap-2 px-3 py-2 rounded hover:bg-slate-800 ${isActive ? "bg-slate-800 text-white" : "text-slate-300"}`
          }>
            <Home className="h-4 w-4" /> Dashboard
          </NavLink>
          <NavLink to="/licencas" className={({ isActive }) =>
            `flex items-center gap-2 px-3 py-2 rounded hover:bg-slate-800 ${isActive ? "bg-slate-800 text-white" : "text-slate-300"}`
          }>
            <Key className="h-4 w-4" /> Licenças
          </NavLink>
          <NavLink to="/configuracoes" className={({ isActive }) =>
            `flex items-center gap-2 px-3 py-2 rounded hover:bg-slate-800 ${isActive ? "bg-slate-800 text-white" : "text-slate-300"}`
          }>
            <Settings className="h-4 w-4" /> Configurações
          </NavLink>
        </nav>
        <button
          onClick={() => { api.logout(); nav("/login"); }}
          className="m-3 flex items-center gap-2 px-3 py-2 rounded border border-slate-700 text-sm text-slate-300 hover:bg-slate-800"
        >
          <LogOut className="h-4 w-4" /> Sair
        </button>
      </aside>
      <main className="flex-1 overflow-auto p-6">
        <Outlet />
      </main>
    </div>
  );
}
