import { useQuery } from "@tanstack/react-query";
import { ShieldCheck, Timer, ShieldAlert } from "lucide-react";

type Lic = {
  valido: boolean;
  status: string;          // ativa | trial_local | trial_expirado | expirada
  trial: boolean;
  dias_restantes: number;
  expira_em: string;
};

export default function LicencaBadge() {
  const { data } = useQuery<Lic>({
    queryKey: ["licenca-badge"],
    queryFn: () => fetch("/api/licenca/status").then(r => r.json()),
    refetchInterval: 60_000,
  });
  if (!data) return null;

  const trialLocal = data.status === "trial_local";
  const trialExp = data.status === "trial_expirado";
  const expirado = data.status === "expirada" || !data.valido;

  // escolha do estilo
  let Icon = ShieldCheck;
  let label = "Licenciado";
  let cor = "bg-emerald-500/20 text-emerald-200 border-emerald-500/30";

  if (trialLocal) {
    Icon = Timer;
    label = `Trial · ${data.dias_restantes}d`;
    cor = "bg-amber-500/20 text-amber-200 border-amber-500/30";
  } else if (data.trial && data.valido) {
    Icon = Timer;
    label = `Trial · ${data.dias_restantes}d`;
    cor = "bg-brand-500/20 text-brand-200 border-brand-500/30";
  } else if (trialExp || expirado) {
    Icon = ShieldAlert;
    label = "Expirada";
    cor = "bg-rose-500/20 text-rose-200 border-rose-500/30";
  } else if (data.dias_restantes < 30) {
    Icon = Timer;
    label = `Expira · ${data.dias_restantes}d`;
    cor = "bg-amber-500/20 text-amber-200 border-amber-500/30";
  }

  return (
    <div
      className={`inline-flex items-center gap-1.5 px-2 py-1 rounded border text-[11px] font-medium ${cor}`}
      title={`Licença expira em ${new Date(data.expira_em).toLocaleDateString("pt-BR")}`}
    >
      <Icon className="h-3 w-3" />
      {label}
    </div>
  );
}
