import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, X } from "lucide-react";
import { useState } from "react";

type Licenca = {
  ibge: string;
  cidade: string;
  cliente: string;
  valido: boolean;
  status: string;         // ativa | trial_local | expirada | sem_cache | ...
  trial: boolean;
  expira_em: string;
  dias_restantes: number;
  expirando_em_breve: boolean;
  motivo: string;
  erro_comunicacao: string;
};

async function fetchLicenca(): Promise<Licenca> {
  const r = await fetch("/api/licenca/status");
  if (!r.ok) throw new Error("erro");
  return r.json();
}

export default function LicencaBanner() {
  const [dismiss, setDismiss] = useState(false);
  const { data } = useQuery({
    queryKey: ["licenca-status"],
    queryFn: fetchLicenca,
    refetchInterval: 60_000,     // checa 1x/min
  });

  if (!data || dismiss) return null;

  const trialLocal = data.status === "trial_local";
  const deveExibir = data.expirando_em_breve || data.erro_comunicacao || data.trial || trialLocal;
  if (!deveExibir) return null;

  const cor = trialLocal ? "bg-amber-100 border-amber-300 text-amber-900"
              : data.dias_restantes < 7 ? "bg-rose-100 border-rose-300 text-rose-800"
              : data.trial ? "bg-brand-100 border-brand-300 text-brand-800"
              : "bg-amber-100 border-amber-300 text-amber-800";

  return (
    <div className={`border-b px-4 py-2 text-sm flex items-center gap-2 ${cor}`}>
      <AlertTriangle className="h-4 w-4 shrink-0" />
      <div className="flex-1">
        {trialLocal ? (
          <>
            <b>Modo TRIAL local.</b> Servidor de licenças não configurado —
            sistema funciona, mas sem validação centralizada. Configure{" "}
            <code className="bg-black/10 px-1 rounded">LICENSE_SERVER_URL</code> no <code>.env</code> para ativar a licença oficial.
          </>
        ) : (
          <>
            {data.trial && <b>Versão TRIAL — </b>}
            Licença expira em <b>{data.dias_restantes} dia(s)</b> ({new Date(data.expira_em).toLocaleDateString("pt-BR")}).
            {" "}Para renovar, entre em contato com o suporte.
            {data.erro_comunicacao && (
              <span className="ml-2 opacity-70 text-xs">({data.erro_comunicacao})</span>
            )}
          </>
        )}
      </div>
      <button onClick={() => setDismiss(true)} className="p-1 hover:bg-black/10 rounded">
        <X className="h-4 w-4" />
      </button>
    </div>
  );
}
