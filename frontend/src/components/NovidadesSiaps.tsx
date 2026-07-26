import { useEffect, useState } from "react";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { cn, conceitoClasses, conceitoLabel } from "@/lib/utils";
import { Sparkles, X, ClipboardCheck, Link2, Activity } from "lucide-react";

// Aviso de "o que há de novo" exibido UMA vez por usuário/navegador.
// Para reexibir num futuro anúncio, basta trocar a versão da chave abaixo.
const STORAGE_KEY = "megaaps:novidade:siaps-2026";

const CONCEITOS = ["OTIMO", "BOM", "SUFICIENTE", "REGULAR"] as const;

export default function NovidadesSiaps() {
  const [aberto, setAberto] = useState(false);

  useEffect(() => {
    try {
      if (!localStorage.getItem(STORAGE_KEY)) setAberto(true);
    } catch {
      /* localStorage indisponível → não mostra */
    }
  }, []);

  function fechar() {
    try {
      localStorage.setItem(STORAGE_KEY, new Date().toISOString());
    } catch {
      /* ignora */
    }
    setAberto(false);
  }

  if (!aberto) return null;

  return (
    <div
      className="fixed inset-0 z-[60] flex items-center justify-center bg-black/50 p-4"
      onClick={fechar}
      role="dialog"
      aria-modal="true"
    >
      <div className="w-full max-w-lg" onClick={(e) => e.stopPropagation()}>
        <Card className="max-h-[90vh] overflow-y-auto">
          {/* Cabeçalho */}
          <div className="relative rounded-t-xl bg-gradient-to-br from-brand-600 to-brand-700 px-6 py-5 text-white">
            <button
              onClick={fechar}
              aria-label="Fechar"
              className="absolute right-3 top-3 rounded-md p-1 text-white/80 hover:bg-white/20 hover:text-white"
            >
              <X className="h-5 w-5" />
            </button>
            <div className="flex items-center gap-2">
              <Sparkles className="h-6 w-6" />
              <span className="rounded-full bg-white/20 px-2 py-0.5 text-[11px] font-semibold uppercase tracking-wide">
                Novidade
              </span>
            </div>
            <h2 className="mt-2 text-xl font-bold">Mega APS atualizado</h2>
            <p className="text-sm text-white/85">
              Novo modelo de cofinanciamento da APS — SIAPS
            </p>
          </div>

          {/* Corpo */}
          <div className="space-y-4 px-6 py-5 text-sm text-slate-700">
            <p>
              O cálculo dos indicadores foi atualizado do{" "}
              <b>Previne Brasil (ISF)</b> para o <b>modelo vigente do SIAPS</b>{" "}
              (Portaria GM/MS nº 3.493/2024).
            </p>

            <div>
              <div className="mb-2 font-semibold text-slate-800">
                O que muda para você
              </div>
              <ul className="space-y-2">
                <li className="flex gap-2">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-brand-500" />
                  <span>
                    Cada indicador agora recebe um <b>conceito</b>, no lugar do
                    antigo “atingiu / não atingiu a meta”:
                  </span>
                </li>
              </ul>
              <div className="mt-2 flex flex-wrap gap-2 pl-3.5">
                {CONCEITOS.map((c) => (
                  <span
                    key={c}
                    className={cn(
                      "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold",
                      conceitoClasses(c),
                    )}
                  >
                    {conceitoLabel(c)}
                  </span>
                ))}
              </div>
              <ul className="mt-3 space-y-2">
                <li className="flex gap-2">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-brand-500" />
                  <span>
                    A <b>nota de cada componente</b> (0 a 10) é a média dos
                    conceitos, <b>ponderada pelo peso</b> de cada indicador.
                  </span>
                </li>
              </ul>
            </div>

            <div>
              <div className="mb-2 font-semibold text-slate-800">
                Componentes do modelo vigente
              </div>
              <div className="space-y-2">
                <div className="flex items-start gap-2">
                  <ClipboardCheck className="mt-0.5 h-4 w-4 shrink-0 text-brand-600" />
                  <span>
                    <b>Qualidade</b> — eSF/eAP, Saúde Bucal (eSB) e eMulti.
                  </span>
                </div>
                <div className="flex items-start gap-2">
                  <Link2 className="mt-0.5 h-4 w-4 shrink-0 text-brand-600" />
                  <span>
                    <b>Vínculo e Acompanhamento Territorial (CVAT)</b> —
                    cobertura cadastral e acompanhamento ativo da população.
                  </span>
                </div>
                <div className="flex items-start gap-2">
                  <Activity className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
                  <span>
                    O <b>ISF (Previne Brasil)</b> continua disponível, marcado
                    como <b>Legado</b>, para comparação.
                  </span>
                </div>
              </div>
            </div>

            <p className="rounded-md border border-sky-200 bg-sky-50 px-3 py-2 text-xs text-sky-800">
              Os valores são calculados localmente pelo Mega APS para{" "}
              <b>previsão e auditoria</b> antes do envio ao SIAPS.
            </p>
          </div>

          {/* Rodapé */}
          <div className="flex justify-end gap-2 border-t border-slate-100 px-6 py-4">
            <Button onClick={fechar}>Entendi</Button>
          </div>
        </Card>
      </div>
    </div>
  );
}
