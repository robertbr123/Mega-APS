import { useQuery } from "@tanstack/react-query";
import { ShieldAlert, Mail, RefreshCw } from "lucide-react";
import { useState } from "react";

async function status() {
  const r = await fetch("/api/licenca/status");
  return r.json();
}

export default function LicencaBloqueada() {
  const { data, refetch } = useQuery({ queryKey: ["licenca-bloq"], queryFn: status });
  const [recheck, setRecheck] = useState(false);

  async function revalidar() {
    setRecheck(true);
    await fetch("/api/licenca/revalidar", { method: "POST" });
    await refetch();
    setRecheck(false);
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-900 to-rose-950 p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md overflow-hidden">
        <div className="bg-gradient-to-r from-rose-700 to-rose-900 p-6 text-white text-center">
          <div className="inline-flex h-16 w-16 rounded-full bg-white/10 items-center justify-center mb-3">
            <ShieldAlert className="h-8 w-8" />
          </div>
          <h1 className="text-2xl font-bold">Licença inválida</h1>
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
            <RefreshCw className={`h-4 w-4 ${recheck ? "animate-spin" : ""}`} /> Tentar revalidar agora
          </button>
          {data?.erro_comunicacao && (
            <p className="text-xs text-slate-500 text-center">
              {data.erro_comunicacao}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
