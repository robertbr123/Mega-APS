import clsx, { type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function fmtPct(v: number | null | undefined, digits = 1): string {
  if (v == null || isNaN(v as number)) return "—";
  return `${v.toFixed(digits)}%`;
}

export function fmtInt(v: number | null | undefined): string {
  if (v == null) return "—";
  return new Intl.NumberFormat("pt-BR").format(v);
}

export function fmtDate(iso: string | null | undefined): string {
  if (!iso) return "—";
  const d = new Date(iso);
  if (isNaN(d.getTime())) return "—";
  return d.toLocaleDateString("pt-BR");
}

export function calcAge(dtNasc: string | null | undefined): number | null {
  if (!dtNasc) return null;
  const d = new Date(dtNasc);
  if (isNaN(d.getTime())) return null;
  const diff = Date.now() - d.getTime();
  return Math.floor(diff / (365.25 * 24 * 60 * 60 * 1000));
}

export function formatCPF(v?: string | null): string {
  if (!v) return "—";
  const n = v.replace(/\D/g, "");
  if (n.length !== 11) return v;
  return `${n.slice(0,3)}.${n.slice(3,6)}.${n.slice(6,9)}-${n.slice(9)}`;
}

export function formatCNS(v?: string | null): string {
  if (!v) return "—";
  const n = v.replace(/\D/g, "");
  if (n.length !== 15) return v;
  return `${n.slice(0,3)} ${n.slice(3,7)} ${n.slice(7,11)} ${n.slice(11)}`;
}

// ---------------------------------------------------------------------------
// Conceito do modelo vigente (SIAPS): Ótimo / Bom / Suficiente / Regular.
// Substitui o binário verde/vermelho por 4 faixas de cor.
// ---------------------------------------------------------------------------
export type Conceito = "OTIMO" | "BOM" | "SUFICIENTE" | "REGULAR" | "";

export const CONCEITO_LABEL: Record<string, string> = {
  OTIMO: "Ótimo", BOM: "Bom", SUFICIENTE: "Suficiente", REGULAR: "Regular",
};

/** Classes Tailwind (texto/fundo/borda) para o selo de conceito. */
export function conceitoClasses(c?: string): string {
  switch (c) {
    case "OTIMO":      return "text-emerald-700 bg-emerald-50 border-emerald-200";
    case "BOM":        return "text-lime-700 bg-lime-50 border-lime-200";
    case "SUFICIENTE": return "text-amber-700 bg-amber-50 border-amber-200";
    case "REGULAR":    return "text-red-700 bg-red-50 border-red-200";
    default:           return "text-slate-500 bg-slate-50 border-slate-200";
  }
}

/** Cor sólida (para gráficos/barras) por conceito. */
export function conceitoCor(c?: string): string {
  switch (c) {
    case "OTIMO":      return "#059669"; // emerald-600
    case "BOM":        return "#65a30d"; // lime-600
    case "SUFICIENTE": return "#d97706"; // amber-600
    case "REGULAR":    return "#dc2626"; // red-600
    default:           return "#94a3b8"; // slate-400
  }
}

export function conceitoLabel(c?: string): string {
  return c ? (CONCEITO_LABEL[c] ?? c) : "—";
}
