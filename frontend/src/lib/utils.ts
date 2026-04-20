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
