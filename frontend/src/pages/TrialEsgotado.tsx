import { useQuery } from "@tanstack/react-query";
import { ShieldOff, Mail, MessageCircle, RefreshCw } from "lucide-react";
import { useState } from "react";

async function statusLicenca() {
  const r = await fetch("/api/licenca/status");
  return r.json();
}

export default function TrialEsgotado() {
  const { data } = useQuery({ queryKey: ["licenca-trial-esgotado"], queryFn: statusLicenca });
  const [verificando, setVerificando] = useState(false);

  // Se por acaso a licença foi reativada (municipio contratou), recarrega
  async function checarReativacao() {
    setVerificando(true);
    try {
      const r = await fetch("/api/licenca/revalidar", { method: "POST" });
      const d = await r.json();
      if (d.valido) window.location.reload();
    } catch {
      // silencioso
    } finally {
      setVerificando(false);
    }
  }

  const email = data?.contato_email || "";
  const whatsapp = data?.contato_whatsapp || "";
  const logoUrl = data?.contato_logo_url || "";
  const nomeSistema = data?.contato_nome_sistema || "Mega APS";
  const mensagem =
    data?.contato_mensagem ||
    "O período de avaliação gratuita para este município já foi utilizado. Para contratar, entre em contato conosco.";
  const cidade = data?.cidade || "";
  const ibge = data?.ibge || "";

  // Formata número de WhatsApp: remove não-numéricos e adiciona prefixo
  function whatsappUrl(tel: string, msg: string) {
    const num = tel.replace(/\D/g, "");
    return `https://wa.me/${num}?text=${encodeURIComponent(msg)}`;
  }

  const waMensagem = `Olá! Gostaria de contratar o ${nomeSistema} para o município de ${cidade} (IBGE ${ibge}). O período trial já foi utilizado.`;

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 to-amber-950 p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-lg overflow-hidden">

        {/* Cabeçalho */}
        <div className="bg-gradient-to-r from-amber-600 to-amber-800 p-8 text-white text-center">
          {logoUrl ? (
            <img src={logoUrl} alt={nomeSistema} className="h-16 w-auto mx-auto mb-4 object-contain" />
          ) : (
            <div className="inline-flex h-16 w-16 rounded-full bg-white/10 items-center justify-center mb-4">
              <ShieldOff className="h-8 w-8" />
            </div>
          )}
          <h1 className="text-2xl font-bold">{nomeSistema}</h1>
          <p className="text-white/80 text-sm mt-1">Período de avaliação encerrado</p>
        </div>

        {/* Corpo */}
        <div className="p-6 space-y-5">
          {cidade && (
            <div className="text-center">
              <span className="text-sm font-medium text-slate-700">{cidade}</span>
              {ibge && <span className="ml-2 text-xs text-slate-400">IBGE {ibge}</span>}
            </div>
          )}

          <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 text-sm text-amber-900 text-center leading-relaxed">
            {mensagem}
          </div>

          <p className="text-sm text-slate-600 text-center">
            Entre em contato para obter uma proposta e contratar o sistema:
          </p>

          <div className="space-y-3">
            {whatsapp && (
              <a
                href={whatsappUrl(whatsapp, waMensagem)}
                target="_blank"
                rel="noopener noreferrer"
                className="w-full flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg py-3 font-medium text-sm transition-colors"
              >
                <MessageCircle className="h-5 w-5" />
                Falar pelo WhatsApp
              </a>
            )}

            {email && (
              <a
                href={`mailto:${email}?subject=Contratação ${nomeSistema} — ${cidade}&body=${encodeURIComponent(waMensagem)}`}
                className="w-full flex items-center justify-center gap-2 bg-brand-600 hover:bg-brand-700 text-white rounded-lg py-3 font-medium text-sm transition-colors"
              >
                <Mail className="h-5 w-5" />
                Enviar e-mail
              </a>
            )}

            {!email && !whatsapp && (
              <div className="text-center text-sm text-slate-400 py-2">
                Entre em contato com o fornecedor do sistema para reativar o acesso.
              </div>
            )}
          </div>

          {/* Verificar se foi reativado */}
          <button
            onClick={checarReativacao}
            disabled={verificando}
            className="w-full flex items-center justify-center gap-2 border border-slate-200 hover:bg-slate-50 text-slate-500 rounded-lg py-2 text-xs transition-colors"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${verificando ? "animate-spin" : ""}`} />
            {verificando ? "Verificando…" : "Já contratei, verificar agora"}
          </button>
        </div>
      </div>
    </div>
  );
}
