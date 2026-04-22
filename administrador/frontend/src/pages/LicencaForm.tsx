import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { api, Licenca } from "@/lib/api";
import { ArrowLeft, Save, AlertCircle } from "lucide-react";

const MODULOS = [
  { codigo: "isf", nome: "ISF · Previne Brasil" },
  { codigo: "qualidade", nome: "Componente Qualidade" },
  { codigo: "bpa", nome: "Produção BPA" },
  { codigo: "cadastro", nome: "Análise de cadastro" },
  { codigo: "bf", nome: "Bolsa Família" },
  { codigo: "pse", nome: "PSE — Saúde na Escola" },
  { codigo: "territorio", nome: "Território + Mapa" },
];

export default function LicencaForm() {
  const { id } = useParams();
  const nav = useNavigate();
  const editando = !!id;

  const [form, setForm] = useState<Partial<Licenca>>({
    ibge: "",
    cidade: "",
    uf: "",
    cliente_nome: "",
    email_contato: "",
    telefone: "",
    status: "ativa",
    trial: false,
    expira_em: "",
    modulos: ["isf", "qualidade", "bpa"],
    observacoes: "",
    nome_secretario: "",
    responsavel_instalacao: "",
  });
  const [erro, setErro] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const q = useQuery({
    queryKey: ["licenca", id],
    queryFn: () => api.obterLicenca(Number(id)),
    enabled: editando,
  });

  useEffect(() => { if (q.data) setForm(q.data); }, [q.data]);

  function toggleModulo(m: string) {
    const list = form.modulos || [];
    setForm({
      ...form,
      modulos: list.includes(m) ? list.filter(x => x !== m) : [...list, m],
    });
  }

  async function salvar(e: React.FormEvent) {
    e.preventDefault();
    setErro(null); setSaving(true);
    try {
      if (editando) {
        await api.editarLicenca(Number(id), form);
      } else {
        await api.criarLicenca(form);
      }
      nav("/licencas");
    } catch (e: any) {
      setErro(e.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="max-w-3xl">
      <button onClick={() => nav(-1)}
        className="text-sm text-slate-600 hover:text-slate-900 flex items-center gap-1 mb-4">
        <ArrowLeft className="h-4 w-4" /> Voltar
      </button>
      <h1 className="text-2xl font-semibold mb-4">
        {editando ? "Editar licença" : "Nova licença"}
      </h1>

      <form onSubmit={salvar} className="bg-white border border-slate-200 rounded-lg p-6 space-y-5">

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Código IBGE *</label>
            <input value={form.ibge || ""} onChange={e => setForm({ ...form, ibge: e.target.value })}
              required disabled={editando} pattern="\d{6,7}"
              placeholder="1301803"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm disabled:bg-slate-100" />
          </div>
          <div className="md:col-span-2">
            <label className="block text-xs font-medium text-slate-600 mb-1">Cidade *</label>
            <input value={form.cidade || ""} onChange={e => setForm({ ...form, cidade: e.target.value })}
              required placeholder="Ipixuna"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">UF</label>
            <input value={form.uf || ""} onChange={e => setForm({ ...form, uf: e.target.value.toUpperCase() })}
              maxLength={2} placeholder="AM"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div className="md:col-span-2">
            <label className="block text-xs font-medium text-slate-600 mb-1">Cliente *</label>
            <input value={form.cliente_nome || ""} onChange={e => setForm({ ...form, cliente_nome: e.target.value })}
              required placeholder="SMS Ipixuna/AM"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm" />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">E-mail de contato</label>
            <input type="email" value={form.email_contato || ""} onChange={e => setForm({ ...form, email_contato: e.target.value })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Telefone</label>
            <input value={form.telefone || ""} onChange={e => setForm({ ...form, telefone: e.target.value })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm" />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Secretário(a) de Saúde</label>
            <input value={form.nome_secretario || ""} onChange={e => setForm({ ...form, nome_secretario: e.target.value })}
              placeholder="Nome completo do secretário"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Responsável pela instalação</label>
            <input value={form.responsavel_instalacao || ""} onChange={e => setForm({ ...form, responsavel_instalacao: e.target.value })}
              placeholder="Nome + contato do técnico responsável"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm" />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Status *</label>
            <select value={form.status} onChange={e => setForm({ ...form, status: e.target.value as any })}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm">
              <option value="ativa">Ativa</option>
              <option value="suspensa">Suspensa</option>
              <option value="aguardando_aprovacao">Aguardando aprovação</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Expira em *</label>
            <input type="date" value={form.expira_em || ""}
              onChange={e => setForm({ ...form, expira_em: e.target.value })} required
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <div className="flex items-end">
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" checked={form.trial || false}
                onChange={e => setForm({ ...form, trial: e.target.checked })}
                className="h-4 w-4 rounded text-brand-600" />
              <span className="text-sm text-slate-700">É trial (teste gratuito)</span>
            </label>
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600 mb-2">Módulos liberados</label>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
            {MODULOS.map(m => (
              <label key={m.codigo} className="flex items-center gap-2 p-2 border border-slate-200 rounded cursor-pointer hover:bg-slate-50">
                <input type="checkbox"
                  checked={(form.modulos || []).includes(m.codigo)}
                  onChange={() => toggleModulo(m.codigo)}
                  className="h-4 w-4 rounded text-brand-600" />
                <span className="text-sm">{m.nome}</span>
              </label>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">Observações internas</label>
          <textarea value={form.observacoes || ""} onChange={e => setForm({ ...form, observacoes: e.target.value })}
            rows={3}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm" />
        </div>

        {erro && (
          <div className="bg-rose-50 border border-rose-200 rounded-md p-3 text-sm text-rose-700 flex items-start gap-2">
            <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />{erro}
          </div>
        )}

        <div className="flex justify-end gap-2">
          <button type="button" onClick={() => nav("/licencas")}
            className="px-4 py-2 rounded text-sm text-slate-700 hover:bg-slate-100">Cancelar</button>
          <button type="submit" disabled={saving}
            className="bg-brand-600 hover:bg-brand-700 disabled:opacity-60 text-white px-4 py-2 rounded-md flex items-center gap-2 text-sm font-medium">
            <Save className="h-4 w-4" /> {saving ? "Salvando..." : "Salvar licença"}
          </button>
        </div>
      </form>
    </div>
  );
}
