import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { ClipboardCheck, Loader2, AlertCircle, CheckCircle2 } from "lucide-react";

interface LicencaStatus {
  ibge: string;
  cidade: string;
  uf: string;
  setup_completo: boolean;
}

export default function PrimeiroAcesso() {
  const nav = useNavigate();
  const [licenca, setLicenca] = useState<LicencaStatus | null>(null);
  const [form, setForm] = useState({
    cliente_nome: "",
    email_contato: "",
    telefone: "",
    nome_secretario: "",
    responsavel_instalacao: "",
  });
  const [saving, setSaving] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [sucesso, setSucesso] = useState(false);

  useEffect(() => {
    fetch("/api/licenca/status")
      .then(r => r.json())
      .then(d => {
        if (d.setup_completo) nav("/", { replace: true });
        setLicenca(d);
        // Pré-preenche nome do cliente com cidade/UF
        if (d.cidade) {
          setForm(f => ({
            ...f,
            cliente_nome: `SMS ${d.cidade}${d.uf ? `/${d.uf}` : ""}`,
          }));
        }
      });
  }, [nav]);

  async function salvar(e: React.FormEvent) {
    e.preventDefault();
    setErro(null);
    setSaving(true);
    try {
      const r = await fetch("/api/licenca/registrar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Erro ao registrar");
      setSucesso(true);
      setTimeout(() => nav("/", { replace: true }), 2000);
    } catch (e: any) {
      setErro(e.message);
    } finally {
      setSaving(false);
    }
  }

  if (!licenca) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-brand-50 to-slate-100 flex items-center justify-center p-4">
      <div className="w-full max-w-lg">

        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center h-16 w-16 rounded-2xl bg-brand-600 text-white mb-4">
            <ClipboardCheck className="h-8 w-8" />
          </div>
          <h1 className="text-2xl font-bold text-slate-900">Bem-vindo ao Mega APS</h1>
          <p className="text-slate-500 mt-1 text-sm">
            Primeiro acesso detectado. Preencha os dados do município para ativar o sistema.
          </p>
        </div>

        {/* Dados detectados automaticamente */}
        <div className="bg-brand-50 border border-brand-200 rounded-lg p-4 mb-6 flex gap-3">
          <CheckCircle2 className="h-5 w-5 text-brand-600 shrink-0 mt-0.5" />
          <div className="text-sm text-brand-800">
            <strong>Município detectado automaticamente:</strong><br />
            IBGE <strong>{licenca.ibge}</strong> — {licenca.cidade}{licenca.uf ? `/${licenca.uf}` : ""}
          </div>
        </div>

        <form onSubmit={salvar} className="bg-white border border-slate-200 rounded-xl shadow-sm p-6 space-y-4">

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Nome do Cliente / Secretaria *
            </label>
            <input
              value={form.cliente_nome}
              onChange={e => setForm({ ...form, cliente_nome: e.target.value })}
              required
              placeholder="SMS Ipixuna/AM"
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                E-mail de contato *
              </label>
              <input
                type="email"
                value={form.email_contato}
                onChange={e => setForm({ ...form, email_contato: e.target.value })}
                required
                placeholder="saude@municipio.gov.br"
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Telefone</label>
              <input
                value={form.telefone}
                onChange={e => setForm({ ...form, telefone: e.target.value })}
                placeholder="(97) 98411-0000"
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Secretário(a) de Saúde
            </label>
            <input
              value={form.nome_secretario}
              onChange={e => setForm({ ...form, nome_secretario: e.target.value })}
              placeholder="Nome completo do(a) secretário(a)"
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Responsável pela instalação
            </label>
            <input
              value={form.responsavel_instalacao}
              onChange={e => setForm({ ...form, responsavel_instalacao: e.target.value })}
              placeholder="Nome + contato do técnico responsável"
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          {erro && (
            <div className="bg-rose-50 border border-rose-200 rounded-lg p-3 text-sm text-rose-700 flex items-start gap-2">
              <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />{erro}
            </div>
          )}

          {sucesso && (
            <div className="bg-emerald-50 border border-emerald-200 rounded-lg p-3 text-sm text-emerald-700 flex items-center gap-2">
              <CheckCircle2 className="h-4 w-4" /> Cadastro enviado! Redirecionando...
            </div>
          )}

          <button
            type="submit"
            disabled={saving || sucesso}
            className="w-full bg-brand-600 hover:bg-brand-700 disabled:opacity-60 text-white py-2.5 rounded-lg font-medium text-sm flex items-center justify-center gap-2"
          >
            {saving && <Loader2 className="h-4 w-4 animate-spin" />}
            {saving ? "Enviando..." : "Ativar sistema"}
          </button>

          <p className="text-[11px] text-slate-400 text-center">
            Estes dados serão enviados ao servidor Mega APS para ativação do período de avaliação gratuito de 30 dias.
          </p>
        </form>
      </div>
    </div>
  );
}
