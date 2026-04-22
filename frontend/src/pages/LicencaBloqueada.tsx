import { useQuery, useQueryClient } from "@tanstack/react-query";
import { ShieldAlert, AlertTriangle, Mail, RefreshCw, Loader2 } from "lucide-react";
import { useState } from "react";

async function status() {
  const r = await fetch("/api/licenca/status");
  return r.json();
}

export default function LicencaBloqueada() {
  const qc = useQueryClient();
  const { data, refetch } = useQuery({ queryKey: ["licenca-bloq"], queryFn: status });
  const [recheck, setRecheck] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  async function revalidar() {
    setRecheck(true);
    setMsg(null);
    try {
      // 1. Força o backend a buscar direto no servidor admin (ignora cache de 5min)
      const r = await fetch("/api/licenca/revalidar", { method: "POST" });
      const d = await r.json();
      // 2. Invalida TODOS os caches React Query relacionados à licença
      await qc.invalidateQueries({ queryKey: ["licenca-check"] });
      await qc.invalidateQueries({ queryKey: ["licenca-bloq"] });
      await refetch();
      if (d.valido) {
        setMsg("✓ Licença reativada! Recarregando…");
        setTimeout(() => window.location.reload(), 1200);
      } else {
        setMsg("Licença ainda inválida: " + (d.motivo || d.status || ""));
      }
    } catch {
      setMsg("Erro de conexão ao tentar revalidar.");
    } finally {
      setRecheck(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 to-rose-950 p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md overflow-hidden">
        <div className="bg-gradient-to-r from-rose-700 to-rose-900 p-6 text-white text-center">
          <div className="inline-flex h-16 w-16 rounded-full bg-white/10 items-center justify-center mb-3">
            {data?.status === "adulterado" ? <AlertTriangle className="h-8 w-8" /> : <ShieldAlert className="h-8 w-8" />}
          </div>
          <h1 className="text-2xl font-bold">
            {data?.status === "adulterado" ? "Adulteração detectada" : "Licença inválida"}
          </h1>
          <p className="text-white/70 text-sm mt-1">Mega APS não pode abrir</p>
        </div>
        <div className="p-6 space-y-4 text-sm">
          <p className="text-slate-700">
            Seu acesso ao Mega APS está bloqueado. Motivo:
          </p>
          <div className="bg-rose-50 border border-rose-200 rounded p-3">
            <div className="font-medium text-rose-800">{data?.motivo || "Licença inválida ou expirada"}</div>
            {data?.cidade && (
              <div className="text-xs text-rose-700 mt-1">
                {data.cidade} — IBGE {data.ibge}
              </div>
            )}
            {data?.expira_em && (
              <div className="text-xs text-rose-700 mt-1">
                Expirou em: {new Date(data.expira_em).toLocaleDateString("pt-BR")}
              </div>
            )}
          </div>
          <a
            href="mailto:suporte@megaaps.com.br?subject=Renovação de licença"
            className="w-full flex items-center justify-center gap-2 bg-brand-600 hover:bg-brand-700 text-white rounded-md py-2.5 font-medium"
          >
            <Mail className="h-4 w-4" /> Contatar suporte
          </a>
          <button onClick={revalidar} disabled={recheck}
            className="w-full flex items-center justify-center gap-2 border border-slate-300 hover:bg-slate-50 text-slate-700 rounded-md py-2 text-sm">
            {recheck ? <Loader2 className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}
            {recheck ? "Verificando…" : "Tentar revalidar agora"}
          </button>
          {msg && (
            <p className={`text-xs text-center font-medium ${msg.startsWith("✓") ? "text-emerald-600" : "text-slate-500"}`}>
              {msg}
            </p>
          )}
          {data?.erro_comunicacao && (
            <p className="text-xs text-slate-400 text-center">{data.erro_comunicacao}</p>
          )}
        </div>
      </div>
    </div>
  );
}
