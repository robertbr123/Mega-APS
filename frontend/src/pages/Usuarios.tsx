import { useMemo, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Input } from "@/components/ui/Input";
import { fmtDate } from "@/lib/utils";
import { UserPlus, KeyRound, UserCheck, UserX, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import { useToast } from "@/contexts/ToastContext";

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

type UbsEq = {
  nu_cnes: string;
  no_unidade_saude: string;
  equipes: { nu_ine: string; no_equipe: string }[];
};

const ROLES = [
  { id: "admin",      nome: "Administrador",  cor: "danger" as const },
  { id: "gestor",     nome: "Gestor",          cor: "info" as const },
  { id: "medico",     nome: "Médico",          cor: "success" as const },
  { id: "enfermeiro", nome: "Enfermeiro",      cor: "success" as const },
  { id: "odonto",     nome: "Odontólogo",      cor: "warning" as const },
  { id: "tecnico",    nome: "Técnico",         cor: "neutral" as const },
  { id: "acs",        nome: "ACS",             cor: "neutral" as const },
];

export default function Usuarios() {
  const qc = useQueryClient();
  const users = useQuery({ queryKey: ["users"], queryFn: () => get<any[]>("/auth/users") });
  const ubsEq = useQuery({
    queryKey: ["meta", "ubs-equipes"],
    queryFn: () => get<{ unidades: UbsEq[] }>("/meta/ubs-equipes"),
    staleTime: 10 * 60_000,
  });
  const [showNew, setShowNew] = useState(false);
  const [form, setForm] = useState<any>({ role: "tecnico" });
  const [resetUid, setResetUid] = useState<number | null>(null);
  const [novaSenha, setNovaSenha] = useState("");

  // Equipes da UBS selecionada
  const equipesDaUbs = useMemo(() => {
    if (!form.cnes || !ubsEq.data) return [];
    return ubsEq.data.unidades.find((u) => u.nu_cnes === form.cnes)?.equipes ?? [];
  }, [form.cnes, ubsEq.data]);

  const toast = useToast();
  const create = useMutation({
    mutationFn: (b: any) => req("/auth/users", "POST", b),
    onSuccess: (u: any) => {
      qc.invalidateQueries({ queryKey: ["users"] });
      setShowNew(false); setForm({ role: "tecnico" });
      toast.success("Usuário criado", `${u.username} (${u.role})`);
    },
    onError: (e: Error) => toast.error("Falha ao criar usuário", e.message),
  });
  const toggle = useMutation({
    mutationFn: ({ id, ativo }: { id: number; ativo: number }) =>
      req(`/auth/users/${id}`, "PATCH", { ativo }),
    onSuccess: (_, v) => {
      qc.invalidateQueries({ queryKey: ["users"] });
      toast.info(v.ativo ? "Usuário reativado" : "Usuário desativado");
    },
    onError: (e: Error) => toast.error("Falha", e.message),
  });
  const resetPw = useMutation({
    mutationFn: ({ id, nova }: { id: number; nova: string }) =>
      req(`/auth/users/${id}/reset-password`, "POST", { nova }),
    onSuccess: () => { setResetUid(null); setNovaSenha(""); toast.success("Senha redefinida"); },
    onError: (e: Error) => toast.error("Falha ao redefinir senha", e.message),
  });
  const remove = useMutation({
    mutationFn: (id: number) => api.excluirUsuario(id),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["users"] }); toast.success("Usuário excluído"); },
    onError: (e: Error) => toast.error("Falha ao excluir", e.message),
  });

  function confirmarExcluir(u: any) {
    const msg = `Excluir permanentemente o usuário "${u.username}" (${u.full_name})?\n\n` +
      `Esta ação não pode ser desfeita. Para desativar temporariamente use o botão abaixo.`;
    if (confirm(msg)) remove.mutate(u.id);
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Usuários</h1>
        <Button onClick={() => setShowNew(v => !v)}><UserPlus className="h-4 w-4"/> Novo usuário</Button>
      </div>

      {showNew && (
        <Card>
          <CardHeader title="Novo usuário" />
          <CardBody>
            <form className="grid grid-cols-1 md:grid-cols-2 gap-3"
              onSubmit={(e) => { e.preventDefault(); create.mutate(form); }}>
              <div><label className="text-xs text-slate-600">Usuário *</label>
                <Input value={form.username || ""} onChange={(e) => setForm({ ...form, username: e.target.value })} required /></div>
              <div><label className="text-xs text-slate-600">Nome completo *</label>
                <Input value={form.full_name || ""} onChange={(e) => setForm({ ...form, full_name: e.target.value })} required /></div>
              <div><label className="text-xs text-slate-600">Senha (min 6) *</label>
                <Input type="password" value={form.password || ""} onChange={(e) => setForm({ ...form, password: e.target.value })} required minLength={6} /></div>
              <div><label className="text-xs text-slate-600">Perfil *</label>
                <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}
                  className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm">
                  {ROLES.map(r => <option key={r.id} value={r.id}>{r.nome}</option>)}
                </select></div>
              <div><label className="text-xs text-slate-600">Email</label>
                <Input value={form.email || ""} onChange={(e) => setForm({ ...form, email: e.target.value })} /></div>
              <div><label className="text-xs text-slate-600">CBO</label>
                <Input value={form.cbo || ""} onChange={(e) => setForm({ ...form, cbo: e.target.value })} /></div>
              <div><label className="text-xs text-slate-600">CNS</label>
                <Input value={form.cns || ""} onChange={(e) => setForm({ ...form, cns: e.target.value })} /></div>
              <div>
                <label className="text-xs text-slate-600">UBS</label>
                <select
                  value={form.cnes || ""}
                  onChange={(e) => setForm({ ...form, cnes: e.target.value, equipe_ine: "" })}
                  className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm bg-white">
                  <option value="">— Todas (sem restrição) —</option>
                  {(ubsEq.data?.unidades ?? []).map((u) => (
                    <option key={u.nu_cnes} value={u.nu_cnes}>
                      {u.no_unidade_saude} (CNES {u.nu_cnes})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-xs text-slate-600">Equipe</label>
                <select
                  value={form.equipe_ine || ""}
                  onChange={(e) => setForm({ ...form, equipe_ine: e.target.value })}
                  disabled={!form.cnes}
                  className="w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm bg-white disabled:bg-slate-100 disabled:text-slate-400">
                  <option value="">— Todas da UBS —</option>
                  {equipesDaUbs.map((e) => (
                    <option key={e.nu_ine} value={e.nu_ine}>
                      {e.no_equipe} (INE {e.nu_ine})
                    </option>
                  ))}
                </select>
                {!form.cnes && <span className="text-[10px] text-slate-400">selecione a UBS primeiro</span>}
              </div>
              <div><label className="text-xs text-slate-600">Microárea (ACS)</label>
                <Input value={form.microarea || ""} onChange={(e) => setForm({ ...form, microarea: e.target.value })}
                  placeholder="ex: 01" /></div>
              <div className="md:col-span-2 text-xs text-slate-500 bg-sky-50 border border-sky-200 rounded-md p-2">
                💡 Deixando UBS em branco, o usuário verá dados de <b>todas</b> as unidades.
                Escolhendo a UBS, o acesso fica <b>restrito</b> a ela (exceto admin/gestor).
                A Equipe é opcional — restringe ainda mais dentro da UBS.
              </div>
              <div className="md:col-span-2 flex gap-2 mt-2">
                <Button type="submit" disabled={create.isPending}>{create.isPending ? "Salvando..." : "Criar usuário"}</Button>
                <Button type="button" variant="ghost" onClick={() => setShowNew(false)}>Cancelar</Button>
                {create.error && <span className="text-rose-600 text-sm ml-2">{(create.error as Error).message}</span>}
              </div>
            </form>
          </CardBody>
        </Card>
      )}

      <Card>
        <CardHeader title={`${users.data?.length ?? 0} usuários cadastrados`} />
        <CardBody className="p-0">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left">
              <tr>
                <th className="px-4 py-2 font-medium">Usuário</th>
                <th className="px-4 py-2 font-medium">Nome</th>
                <th className="px-4 py-2 font-medium">Perfil</th>
                <th className="px-4 py-2 font-medium">Equipe/MA</th>
                <th className="px-4 py-2 font-medium">Último login</th>
                <th className="px-4 py-2 font-medium">Status</th>
                <th className="px-4 py-2 text-right">Ações</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(users.data ?? []).map((u: any) => {
                const role = ROLES.find(r => r.id === u.role);
                return (
                  <tr key={u.id} className={u.ativo ? "" : "opacity-50"}>
                    <td className="px-4 py-2 font-medium">{u.username}</td>
                    <td className="px-4 py-2">{u.full_name}</td>
                    <td className="px-4 py-2"><Badge variant={role?.cor ?? "neutral"}>{role?.nome ?? u.role}</Badge></td>
                    <td className="px-4 py-2 text-xs">
                      <VinculoCelula cnes={u.cnes} ine={u.equipe_ine} ma={u.microarea} ubsEq={ubsEq.data?.unidades} />
                    </td>
                    <td className="px-4 py-2 text-xs text-slate-500">{u.ultimo_login ? fmtDate(u.ultimo_login) : "—"}</td>
                    <td className="px-4 py-2">{u.ativo
                      ? <Badge variant="success">ativo</Badge>
                      : <Badge variant="danger">inativo</Badge>}</td>
                    <td className="px-4 py-2 text-right">
                      <div className="inline-flex gap-1">
                        <Button size="sm" variant="ghost" onClick={() => setResetUid(u.id)} title="Resetar senha">
                          <KeyRound className="h-3 w-3" />
                        </Button>
                        <Button size="sm" variant="ghost"
                          onClick={() => toggle.mutate({ id: u.id, ativo: u.ativo ? 0 : 1 })}
                          title={u.ativo ? "Desativar (mantém histórico)" : "Ativar"}>
                          {u.ativo ? <UserX className="h-3 w-3 text-rose-500" /> : <UserCheck className="h-3 w-3 text-emerald-500" />}
                        </Button>
                        <Button size="sm" variant="ghost"
                          onClick={() => confirmarExcluir(u)}
                          title="Excluir permanentemente">
                          <Trash2 className="h-3 w-3 text-rose-600" />
                        </Button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </CardBody>
      </Card>

      {resetUid && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50" onClick={() => setResetUid(null)}>
          <Card className="w-full max-w-sm" >
            <div onClick={(e) => e.stopPropagation()}>
              <CardHeader title="Resetar senha" />
              <CardBody>
                <Input type="password" placeholder="Nova senha (min 6)" value={novaSenha}
                  onChange={(e) => setNovaSenha(e.target.value)} minLength={6} />
                <div className="mt-4 flex justify-end gap-2">
                  <Button variant="ghost" onClick={() => setResetUid(null)}>Cancelar</Button>
                  <Button onClick={() => resetPw.mutate({ id: resetUid, nova: novaSenha })}
                    disabled={novaSenha.length < 6 || resetPw.isPending}>Salvar</Button>
                </div>
              </CardBody>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}


function VinculoCelula({ cnes, ine, ma, ubsEq }: {
  cnes?: string | null; ine?: string | null; ma?: string | null; ubsEq?: UbsEq[];
}) {
  if (!cnes && !ine && !ma) return <span className="text-slate-400">sem vínculo (vê tudo)</span>;
  const ubs = ubsEq?.find((u) => u.nu_cnes === cnes);
  const equipe = ubs?.equipes.find((e) => e.nu_ine === ine);
  return (
    <div className="space-y-0.5">
      {ubs && <div className="flex items-center gap-1"><span className="text-slate-400">UBS:</span> {ubs.no_unidade_saude}</div>}
      {!ubs && cnes && <div className="flex items-center gap-1"><span className="text-slate-400">CNES:</span> {cnes}</div>}
      {equipe && <div className="flex items-center gap-1"><span className="text-slate-400">Equipe:</span> {equipe.no_equipe}</div>}
      {!equipe && ine && <div className="flex items-center gap-1"><span className="text-slate-400">INE:</span> {ine}</div>}
      {ma && <div className="flex items-center gap-1"><span className="text-slate-400">Microárea:</span> {ma}</div>}
    </div>
  );
}
