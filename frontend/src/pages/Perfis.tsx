import { Fragment, useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { cn } from "@/lib/utils";
import { useToast } from "@/contexts/ToastContext";
import {
  Shield, Briefcase, Stethoscope, HeartPulse, Smile, Clipboard, UsersRound,
  ShieldCheck, Save, RotateCcw, Info,
} from "lucide-react";

const ICONS: Record<string, any> = {
  Shield, Briefcase, Stethoscope, HeartPulse, Smile, Clipboard, UsersRound,
};

const COR_BG: Record<string, string> = {
  rose: "bg-rose-50 border-rose-200 text-rose-700",
  indigo: "bg-indigo-50 border-indigo-200 text-indigo-700",
  brand: "bg-brand-50 border-brand-200 text-brand-700",
  emerald: "bg-emerald-50 border-emerald-200 text-emerald-700",
  cyan: "bg-cyan-50 border-cyan-200 text-cyan-700",
  amber: "bg-amber-50 border-amber-200 text-amber-700",
  orange: "bg-orange-50 border-orange-200 text-orange-700",
};

export default function Perfis() {
  const toast = useToast();
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["perfis"],
    queryFn: () => api.listarPerfis(),
  });

  // estado local: {role: {codigo: enabled}}
  const [matriz, setMatriz] = useState<Record<string, Record<string, boolean>>>({});
  const [dirtyRoles, setDirtyRoles] = useState<Set<string>>(new Set());
  const [savingRole, setSavingRole] = useState<string | null>(null);

  useEffect(() => {
    if (!data) return;
    const m: Record<string, Record<string, boolean>> = {};
    for (const p of data.perfis) {
      m[p.role] = {};
      for (const perm of data.permissoes) {
        m[p.role][perm.codigo] = perm.roles.includes(p.role);
      }
    }
    setMatriz(m);
    setDirtyRoles(new Set());
  }, [data]);

  if (isLoading) return <div className="text-slate-400">Carregando perfis...</div>;
  if (!data) return <div className="text-rose-600">Erro ao carregar</div>;

  const perfis = data.perfis;
  const permissoes = data.permissoes;
  const usersByRole = data.usuarios_por_perfil;
  const grupos = Array.from(new Set(permissoes.map(p => p.grupo)));

  function toggle(role: string, codigo: string) {
    // Admin: bloqueia toggle das permissões críticas
    if (role === "admin" && ["usuarios.listar", "usuarios.criar", "perfis.view"].includes(codigo)) {
      toast.show("Esta permissão é crítica para o admin e não pode ser alterada.", "warning");
      return;
    }
    setMatriz(m => ({
      ...m,
      [role]: { ...m[role], [codigo]: !m[role][codigo] },
    }));
    setDirtyRoles(s => new Set(s).add(role));
  }

  async function salvar(role: string) {
    setSavingRole(role);
    try {
      await api.salvarPermissoesPerfil(role, matriz[role]);
      toast.show(`Permissões de ${role} salvas`, "success");
      setDirtyRoles(s => { const n = new Set(s); n.delete(role); return n; });
      refetch();
    } catch (e: any) {
      toast.show(e.message || "Erro ao salvar", "error");
    } finally {
      setSavingRole(null);
    }
  }

  async function resetar(role: string) {
    if (!confirm(`Restaurar permissões padrão do perfil ${role}?`)) return;
    setSavingRole(role);
    try {
      await api.resetPermissoesPerfil(role);
      toast.show(`Permissões de ${role} restauradas ao padrão`, "success");
      refetch();
    } catch (e: any) {
      toast.show(e.message || "Erro", "error");
    } finally {
      setSavingRole(null);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <ShieldCheck className="h-6 w-6 text-brand-600" />
          Perfis e permissões
        </h1>
        <p className="text-sm text-slate-500 mt-1">
          Marque/desmarque permissões diretamente na matriz. Salve por perfil usando o botão
          na linha de cada coluna. <code className="bg-slate-100 px-1 rounded">admin</code> tem
          permissões críticas travadas.
        </p>
      </div>

      {/* Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {perfis.map(p => {
          const Icon = ICONS[p.icone] ?? Shield;
          const corClass = COR_BG[p.cor] ?? COR_BG.brand;
          return (
            <Card key={p.role} className={cn("border p-5", corClass)}>
              <div className="flex items-start gap-3">
                <div className="h-11 w-11 rounded-lg bg-white/70 flex items-center justify-center shrink-0">
                  <Icon className="h-6 w-6" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-baseline gap-2">
                    <h2 className="font-semibold">{p.nome}</h2>
                    <span className="text-[10px] uppercase opacity-60">{p.role}</span>
                  </div>
                  <p className="text-xs mt-1 opacity-80 line-clamp-3">{p.descricao}</p>
                  <div className="flex items-center gap-2 mt-2 flex-wrap">
                    <Badge variant="outline">{p.qt_permissoes} permissões</Badge>
                    <span className="text-xs opacity-70">
                      · {usersByRole[p.role] ?? 0} usuário(s) ativo(s)
                    </span>
                  </div>
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Matriz editável */}
      <Card className="p-0 overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-200 bg-slate-50 flex items-start gap-3">
          <Info className="h-5 w-5 text-brand-600 shrink-0 mt-0.5" />
          <div>
            <h2 className="font-semibold text-slate-800">Matriz de permissões</h2>
            <p className="text-xs text-slate-500">
              Clique nas caixas para mudar. Depois use <b>Salvar</b> no cabeçalho da coluna do perfil.
              Um pequeno ponto azul indica que foi alterado do default.
            </p>
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs">
              <tr>
                <th className="px-4 py-2 text-left font-semibold text-slate-600 sticky left-0 bg-slate-50">Permissão</th>
                {perfis.map(p => {
                  const dirty = dirtyRoles.has(p.role);
                  return (
                    <th key={p.role} className="px-2 py-2 text-center min-w-[96px]">
                      <div className="text-[10px] uppercase text-slate-600">{p.role}</div>
                      <div className="flex justify-center gap-1 mt-1">
                        <button
                          onClick={() => salvar(p.role)}
                          disabled={!dirty || savingRole === p.role}
                          title="Salvar alterações deste perfil"
                          className={cn(
                            "h-6 w-6 rounded flex items-center justify-center transition",
                            dirty ? "bg-brand-600 hover:bg-brand-700 text-white"
                                  : "bg-slate-200 text-slate-400"
                          )}
                        >
                          <Save className="h-3.5 w-3.5" />
                        </button>
                        <button
                          onClick={() => resetar(p.role)}
                          disabled={savingRole === p.role}
                          title="Restaurar padrão"
                          className="h-6 w-6 rounded bg-slate-100 hover:bg-slate-200 text-slate-600 flex items-center justify-center"
                        >
                          <RotateCcw className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </th>
                  );
                })}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {grupos.map(grupo => (
                <Fragment key={grupo}>
                  <tr className="bg-slate-50/50">
                    <td colSpan={perfis.length + 1} className="px-4 py-1.5 text-xs font-semibold text-slate-500 uppercase tracking-wide">
                      {grupo}
                    </td>
                  </tr>
                  {permissoes.filter(p => p.grupo === grupo).map(perm => (
                    <tr key={perm.codigo} className="hover:bg-slate-50">
                      <td className="px-4 py-2 sticky left-0 bg-white">
                        <div className="text-slate-800">{perm.nome}</div>
                        <code className="text-[10px] text-slate-400">{perm.codigo}</code>
                      </td>
                      {perfis.map(p => {
                        const enabled = matriz[p.role]?.[perm.codigo] ?? false;
                        const defaultHas = perm.roles_default?.includes(p.role) ?? false;
                        const modificado = enabled !== defaultHas;
                        const critico = p.role === "admin"
                          && ["usuarios.listar", "usuarios.criar", "perfis.view"].includes(perm.codigo);
                        return (
                          <td key={p.role} className="px-2 py-1.5 text-center">
                            <label className={cn("relative inline-flex items-center", critico && "cursor-not-allowed opacity-60")}>
                              <input
                                type="checkbox"
                                checked={enabled}
                                disabled={critico}
                                onChange={() => toggle(p.role, perm.codigo)}
                                className="h-4 w-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500 cursor-pointer"
                              />
                              {modificado && (
                                <span className="absolute -top-0.5 -right-1 h-1.5 w-1.5 rounded-full bg-brand-500" title="Modificado do padrão" />
                              )}
                            </label>
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </Fragment>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
