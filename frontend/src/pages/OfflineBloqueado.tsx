import { useQuery } from "@tanstack/react-query";
import { WifiOff, RefreshCw, Loader2, Mail, Phone } from "lucide-react";
import { useState } from "react";

export default function OfflineBloqueado() {
  const [recheck, setRecheck] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  const { data, refetch } = useQuery({
    queryKey: ["licenca-check"],
    queryFn: async () => (await fetch("/api/licenca/status")).json(),
  });

  async function tentarReconectar() {
    setRecheck(true);
    setMsg(null);
    try {
      const r = await fetch("/api/licenca/revalidar", { method: "POST" });
      const d = await r.json();
      await refetch();
      if (d.valido) {
        setMsg("✓ Conexão restaurada! Recarregando…");
        setTimeout(() => window.location.reload(), 1200);
      } else if (d.status === "offline_bloqueado") {
        setMsg("Ainda sem conexão com o servidor de licenças. Verifique a internet e tente novamente.");
      } else {
        setMsg("Licença atualizada: " + (d.motivo || d.status || ""));
      }
    } catch {
      setMsg("Erro ao tentar conectar. Verifique a internet.");
    } finally {
      setRecheck(false);
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-slate-700 to-slate-900 p-6 text-white text-center">
          <div className="inline-flex h-16 w-16 rounded-full bg-white/10 items-center justify-center mb-3">
            <WifiOff className="h-8 w-8" />
          </div>
          <h1 className="text-2xl font-bold">Acesso bloqueado</h1>
          <p className="text-white/70 text-sm mt-1">Validação offline expirada</p>
        </div>

        <div className="p-6 space-y-4 text-sm">
          <p className="text-slate-700">
            O sistema ficou sem conexão com o servidor de licenças por mais de{" "}
            <strong>7 dias</strong>. Por segurança, o acesso foi suspenso
            até que a conexão seja restabelecida.
          </p>

          <div className="bg-slate-50 border border-slate-200 rounded-lg p-3 text-slate-600 text-xs space-y-1">
            <div><strong>O que fazer:</strong></div>
            <ol className="list-decimal list-inside space-y-1">
              <li>Verifique a conexão de internet do servidor</li>
              <li>Confirme que <code className="bg-slate-100 px-1 rounded">api-mega.linket.com.br</code> está acessível</li>
              <li>Clique em "Tentar reconectar" abaixo</li>
            </ol>
          </div>

          {msg && (
            <div className={`rounded-lg px-3 py-2 text-xs ${
              msg.startsWith("✓")
                ? "bg-emerald-50 border border-emerald-200 text-emerald-700"
                : "bg-rose-50 border border-rose-200 text-rose-700"
            }`}>
              {msg}
            </div>
          )}

          {/* Contato */}
          {(data?.contato_email || data?.contato_whatsapp) && (
            <div className="space-y-2 pt-1">
              <p className="text-xs font-medium text-slate-500 uppercase tracking-wide">Precisa de ajuda?</p>
              {data.contato_email && (
                <a href={`mailto:${data.contato_email}`} className="flex items-center gap-2 text-brand-700 hover:text-brand-900">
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
            onClick={tentarReconectar}
            disabled={recheck}
            className="w-full flex items-center justify-center gap-2 bg-brand-700 hover:bg-brand-800 disabled:opacity-50 text-white rounded-lg py-2.5 font-semibold transition-colors"
          >
            {recheck ? <Loader2 size={15} className="animate-spin" /> : <RefreshCw size={15} />}
            {recheck ? "Conectando…" : "Tentar reconectar"}
          </button>
        </div>
      </div>
    </div>
  );
}
