import { useQuery } from "@tanstack/react-query";
import { Clock, Mail, Phone, RefreshCw, Loader2 } from "lucide-react";
import { useState } from "react";

export default function AguardandoAprovacao() {
  const [recheck, setRecheck] = useState(false);

  const { data, refetch } = useQuery({
    queryKey: ["licenca-check"],
    queryFn: async () => (await fetch("/api/licenca/status")).json(),
    refetchInterval: 30_000, // Revalida a cada 30s automaticamente
  });

  async function verificarAgora() {
    setRecheck(true);
    try {
      await fetch("/api/licenca/revalidar", { method: "POST" });
      await refetch();
    } finally {
      setRecheck(false);
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-brand-700 to-brand-900 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-brand-700 to-brand-800 p-6 text-white text-center">
          <div className="inline-flex h-16 w-16 rounded-full bg-white/10 items-center justify-center mb-3">
            <Clock className="h-8 w-8" />
          </div>
          <h1 className="text-2xl font-bold">Aguardando aprovação</h1>
          <p className="text-white/70 text-sm mt-1">Mega APS — Acesso em análise</p>
        </div>

        <div className="p-6 space-y-4 text-sm">
          <p className="text-slate-700">
            Seu cadastro foi recebido com sucesso! Nossa equipe está analisando as informações
            e em breve seu acesso será liberado.
          </p>

          {data?.cidade && data.cidade !== "Aguardando cadastro" && (
            <div className="bg-brand-50 border border-brand-200 rounded-lg p-3">
              <div className="font-semibold text-brand-800">{data.cidade}</div>
              <div className="text-xs text-brand-600 mt-0.5">IBGE {data.ibge}</div>
            </div>
          )}

          <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 text-amber-800 text-xs">
            <strong>O que acontece agora?</strong>
            <ul className="mt-1 space-y-1 list-disc list-inside">
              <li>Você receberá uma confirmação por e-mail</li>
              <li>O acesso é liberado em até 24 horas úteis</li>
              <li>Esta tela atualiza automaticamente quando aprovado</li>
            </ul>
          </div>

          {/* Contato */}
          {(data?.contato_email || data?.contato_whatsapp) && (
            <div className="space-y-2">
              <p className="text-xs font-medium text-slate-500 uppercase tracking-wide">Dúvidas? Entre em contato</p>
              {data.contato_email && (
                <a
                  href={`mailto:${data.contato_email}`}
                  className="flex items-center gap-2 text-brand-700 hover:text-brand-900"
                >
                  <Mail size={14} />
                  {data.contato_email}
                </a>
              )}
              {data.contato_whatsapp && (
                <a
                  href={`https://wa.me/${data.contato_whatsapp.replace(/\D/g, "")}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-emerald-700 hover:text-emerald-900"
                >
                  <Phone size={14} />
                  {data.contato_whatsapp}
                </a>
              )}
            </div>
          )}

          <button
            onClick={verificarAgora}
            disabled={recheck}
            className="w-full flex items-center justify-center gap-2 border border-brand-300 text-brand-700 hover:bg-brand-50 disabled:opacity-50 rounded-lg py-2 text-sm font-medium transition-colors"
          >
            {recheck ? <Loader2 size={14} className="animate-spin" /> : <RefreshCw size={14} />}
            {recheck ? "Verificando…" : "Verificar aprovação agora"}
          </button>
        </div>
      </div>
    </div>
  );
}
