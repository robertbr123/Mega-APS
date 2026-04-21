import { useQuery, useMutation } from "@tanstack/react-query";
import { AlertTriangle, X, Download, RefreshCw } from "lucide-react";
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
  versao_atual?: string;
  versao_disponivel?: string;
  url_download?: string;
};

async function fetchLicenca(): Promise<Licenca> {
  const r = await fetch("/api/licenca/status");
  if (!r.ok) throw new Error("erro");
  return r.json();
}

async function dispararAtualizacao(): Promise<{ ok: boolean; mensagem: string }> {
  const r = await fetch("/api/sistema/atualizar", { method: "POST" });
  if (!r.ok) {
    const d = await r.json().catch(() => ({}));
    throw new Error(d.detail || "Erro ao iniciar atualização");
  }
  return r.json();
}

function _parseVer(v: string): number[] {
  try { return v.split(".").map(Number); }
  catch { return [0]; }
}

function _temUpdate(atual?: string, disponivel?: string): boolean {
  if (!atual || !disponivel) return false;
  const a = _parseVer(atual);
  const d = _parseVer(disponivel);
  for (let i = 0; i < Math.max(a.length, d.length); i++) {
    const ai = a[i] ?? 0;
    const di = d[i] ?? 0;
    if (di > ai) return true;
    if (di < ai) return false;
  }
  return false;
}

export default function LicencaBanner() {
  const [dismiss, setDismiss] = useState(false);
  const [updateDismiss, setUpdateDismiss] = useState(false);
  const [updateMsg, setUpdateMsg] = useState("");
  const { data } = useQuery({
    queryKey: ["licenca-status"],
    queryFn: fetchLicenca,
    refetchInterval: 60_000,     // checa 1x/min
  });

  const atualizar = useMutation({
    mutationFn: dispararAtualizacao,
    onSuccess: (res) => setUpdateMsg(res.mensagem),
    onError: (err: Error) => setUpdateMsg(`Erro: ${err.message}`),
  });

  if (!data) return null;

  const temUpdate = _temUpdate(data.versao_atual, data.versao_disponivel);

  const trialLocal = data.status === "trial_local";
  const deveExibir = data.expirando_em_breve || data.erro_comunicacao || data.trial || trialLocal;

  return (
    <>
      {/* Banner de atualização disponível */}
      {temUpdate && !updateDismiss && (
        <div className="border-b px-4 py-2 text-sm flex items-center gap-2 bg-blue-50 border-blue-200 text-blue-900">
          <Download className="h-4 w-4 shrink-0 text-blue-600" />
          <div className="flex-1">
            <b>Nova versão disponível: {data.versao_disponivel}</b>
            {" "}(instalada: {data.versao_atual})
            {updateMsg ? (
              <span className="ml-2 font-medium text-blue-700"> — {updateMsg}</span>
            ) : (
              <>
                {data.url_download && (
                  <button
                    onClick={() => atualizar.mutate()}
                    disabled={atualizar.isPending}
                    className="ml-3 inline-flex items-center gap-1 bg-blue-600 hover:bg-blue-700 disabled:opacity-60 text-white text-xs font-medium px-2.5 py-1 rounded-md transition-colors"
                  >
                    <RefreshCw className={`h-3 w-3 ${atualizar.isPending ? "animate-spin" : ""}`} />
                    {atualizar.isPending ? "Iniciando..." : "Atualizar agora"}
                  </button>
                )}
                {!data.url_download && (
                  <span className="ml-2 text-xs text-blue-600">Entre em contato com o suporte para baixar a atualização.</span>
                )}
              </>
            )}
          </div>
          <button onClick={() => setUpdateDismiss(true)} className="hover:text-blue-700 ml-2">
            <X className="h-4 w-4" />
          </button>
        </div>
      )}

      {/* Banner de licença / trial */}
      {deveExibir && !dismiss && (
        <div className={`border-b px-4 py-2 text-sm flex items-center gap-2 ${
          trialLocal ? "bg-amber-100 border-amber-300 text-amber-900"
          : data.dias_restantes < 7 ? "bg-rose-100 border-rose-300 text-rose-800"
          : data.trial ? "bg-brand-100 border-brand-300 text-brand-800"
          : "bg-amber-100 border-amber-300 text-amber-800"
        }`}>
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
      )}
    </>
  );
}
