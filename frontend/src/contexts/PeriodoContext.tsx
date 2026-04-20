import { createContext, useContext, useState, ReactNode } from "react";

type Ctx = {
  ano: number;
  quadrimestre: 1 | 2 | 3;
  setAno: (a: number) => void;
  setQuadrimestre: (q: 1 | 2 | 3) => void;
};

const PeriodoContext = createContext<Ctx | null>(null);

function quadrimestreAtual(): 1 | 2 | 3 {
  const m = new Date().getMonth() + 1;
  if (m <= 4) return 1;
  if (m <= 8) return 2;
  return 3;
}

export function PeriodoProvider({ children }: { children: ReactNode }) {
  const [ano, setAno] = useState(new Date().getFullYear());
  const [quadrimestre, setQuadrimestre] = useState<1 | 2 | 3>(quadrimestreAtual());
  return (
    <PeriodoContext.Provider value={{ ano, quadrimestre, setAno, setQuadrimestre }}>
      {children}
    </PeriodoContext.Provider>
  );
}

export function usePeriodo() {
  const ctx = useContext(PeriodoContext);
  if (!ctx) throw new Error("usePeriodo deve estar dentro de PeriodoProvider");
  return ctx;
}

export function periodoIniFim(ano: number, q: 1 | 2 | 3): { ini: string; fim: string } {
  const ini = new Date(ano, (q - 1) * 4, 1);
  const fim = new Date(ano, q * 4, 0);
  const f = (d: Date) => d.toISOString().slice(0, 10);
  return { ini: f(ini), fim: f(fim) };
}
