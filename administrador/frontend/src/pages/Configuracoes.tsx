import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useState, useEffect } from "react";
import { api } from "@/lib/api";
import { Save, Settings, Mail, MessageCircle, Image, Type, FileText, ExternalLink, Tag, Link } from "lucide-react";

export default function Configuracoes() {
  const qc = useQueryClient();
  const cfg = useQuery({ queryKey: ["admin-config"], queryFn: () => api.obterConfig() });

  const [form, setForm] = useState({
    email_contato: "",
    whatsapp: "",
    logo_url: "",
    nome_sistema: "Mega APS",
    mensagem_trial_esgotado: "",
    versao_disponivel: "",
    url_download: "",
  });
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (cfg.data) setForm({ ...form, ...cfg.data });
  }, [cfg.data]);

  const salvar = useMutation({
    mutationFn: () => api.salvarConfig(form),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-config"] });
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    },
  });

  function field(key: keyof typeof form, label: string, icon: React.ReactNode, placeholder?: string, tipo?: string, rows?: number) {
    return (
      <div className="space-y-1">
        <label className="flex items-center gap-1.5 text-sm font-medium text-slate-700">
          {icon} {label}
        </label>
        {rows ? (
          <textarea
            value={form[key]}
            onChange={e => setForm({ ...form, [key]: e.target.value })}
            placeholder={placeholder}
            rows={rows}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-brand-500 focus:border-brand-500 outline-none resize-none"
          />
        ) : (
          <input
            type={tipo || "text"}
            value={form[key]}
            onChange={e => setForm({ ...form, [key]: e.target.value })}
            placeholder={placeholder}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-brand-500 focus:border-brand-500 outline-none"
          />
        )}
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-2xl">
      <div className="flex items-center gap-2">
        <Settings className="h-6 w-6 text-brand-500" />
        <h1 className="text-2xl font-semibold">Configurações do sistema</h1>
      </div>

      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <div className="px-6 py-4 bg-slate-50 border-b border-slate-200">
          <h2 className="font-medium text-slate-800">Identidade e contato</h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Estas informações aparecem nas telas de bloqueio e trial esgotado dos municípios clientes.
          </p>
        </div>
        <div className="p-6 space-y-5">
          {field("nome_sistema", "Nome do sistema", <Type className="h-4 w-4 text-slate-400" />, "Mega APS")}

          {field("email_contato", "E-mail para contato", <Mail className="h-4 w-4 text-slate-400" />, "contato@empresa.com.br", "email")}

          <div className="space-y-1">
            {field("whatsapp", "WhatsApp (com DDD)", <MessageCircle className="h-4 w-4 text-slate-400" />, "5591999999999")}
            <p className="text-xs text-slate-400">
              Formato: código país + DDD + número (ex: 5591999998888). Sem espaços ou traços.
            </p>
          </div>

          <div className="space-y-1">
            {field("logo_url", "URL da logo", <Image className="h-4 w-4 text-slate-400" />, "https://...")}
            {form.logo_url && (
              <div className="flex items-center gap-3 mt-2 p-3 bg-slate-50 rounded-lg border border-slate-200">
                <img
                  src={form.logo_url}
                  alt="Preview"
                  className="h-12 w-auto object-contain rounded"
                  onError={(e) => { (e.target as HTMLImageElement).style.display = "none"; }}
                />
                <a href={form.logo_url} target="_blank" rel="noopener noreferrer"
                  className="text-xs text-brand-600 hover:underline flex items-center gap-1">
                  <ExternalLink className="h-3 w-3" /> Abrir imagem
                </a>
              </div>
            )}
          </div>

          {field(
            "mensagem_trial_esgotado",
            "Mensagem exibida quando trial esgotado",
            <FileText className="h-4 w-4 text-slate-400" />,
            "O período de avaliação gratuita para este município já foi utilizado...",
            "text",
            3,
          )}
        </div>
      </div>

      {/* Preview */}
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <div className="px-6 py-4 bg-slate-50 border-b border-slate-200">
          <h2 className="font-medium text-slate-800">Preview da tela de trial esgotado</h2>
        </div>
        <div className="p-6">
          <div className="rounded-xl overflow-hidden border border-slate-200 max-w-sm mx-auto shadow-md">
            <div className="bg-gradient-to-r from-amber-600 to-amber-800 p-6 text-white text-center">
              {form.logo_url ? (
                <img src={form.logo_url} alt={form.nome_sistema} className="h-12 w-auto mx-auto mb-3 object-contain"
                  onError={(e) => { (e.target as HTMLImageElement).style.display = "none"; }} />
              ) : (
                <div className="inline-flex h-12 w-12 rounded-full bg-white/10 items-center justify-center mb-3 text-xl">🛡️</div>
              )}
              <div className="font-bold">{form.nome_sistema || "Mega APS"}</div>
              <div className="text-white/70 text-xs mt-0.5">Período de avaliação encerrado</div>
            </div>
            <div className="p-4 space-y-3 bg-white">
              <div className="bg-amber-50 border border-amber-100 rounded p-3 text-xs text-amber-900 leading-relaxed text-center">
                {form.mensagem_trial_esgotado || "O período de avaliação gratuita para este município já foi utilizado."}
              </div>
              {form.whatsapp && (
                <div className="bg-emerald-600 text-white rounded py-2 text-xs text-center font-medium">
                  💬 Falar pelo WhatsApp
                </div>
              )}
              {form.email_contato && (
                <div className="bg-brand-600 text-white rounded py-2 text-xs text-center font-medium">
                  ✉️ Enviar e-mail
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Seção de atualização de versão */}
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <div className="px-6 py-4 bg-slate-50 border-b border-slate-200">
          <h2 className="font-medium text-slate-800">Atualização de versão</h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Quando preenchido, os municípios verão um aviso de nova versão disponível com botão de atualização automática.
            Deixe em branco para não exibir nenhum aviso.
          </p>
        </div>
        <div className="p-6 space-y-5">
          <div className="space-y-1">
            <label className="flex items-center gap-1.5 text-sm font-medium text-slate-700">
              <Tag className="h-4 w-4 text-slate-400" /> Versão disponível
            </label>
            <input
              type="text"
              value={form.versao_disponivel}
              onChange={e => setForm({ ...form, versao_disponivel: e.target.value })}
              placeholder="ex: 1.1.0 — vazio = sem aviso de atualização"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-brand-500 focus:border-brand-500 outline-none"
            />
          </div>
          <div className="space-y-1">
            <label className="flex items-center gap-1.5 text-sm font-medium text-slate-700">
              <Link className="h-4 w-4 text-slate-400" /> URL de download (ZIP — GitHub Releases)
            </label>
            <input
              type="url"
              value={form.url_download}
              onChange={e => setForm({ ...form, url_download: e.target.value })}
              placeholder="https://github.com/sua-org/mega-aps/releases/download/v1.1.0/mega-aps.zip"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-brand-500 focus:border-brand-500 outline-none"
            />
          </div>
          {form.versao_disponivel && (
            <div className="bg-blue-50 border border-blue-200 rounded-lg px-4 py-3 text-sm text-blue-800">
              📦 Os municípios verão: <b>"Nova versão {form.versao_disponivel} disponível"</b>
              {form.url_download ? " com botão de atualização automática." : " (sem URL de download configurada)."}
            </div>
          )}
        </div>
      </div>

      <div className="flex items-center gap-3">
        <button
          onClick={() => salvar.mutate()}
          disabled={salvar.isPending}
          className="bg-brand-600 hover:bg-brand-700 disabled:opacity-60 text-white font-medium rounded-md px-5 py-2.5 flex items-center gap-2 text-sm transition-colors"
        >
          <Save className="h-4 w-4" />
          {salvar.isPending ? "Salvando..." : "Salvar configurações"}
        </button>
        {saved && <span className="text-sm text-emerald-600 font-medium">✓ Salvo com sucesso</span>}
      </div>
    </div>
  );
}
