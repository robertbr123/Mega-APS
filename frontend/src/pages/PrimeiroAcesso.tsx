import { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { ClipboardCheck, Loader2, AlertCircle, CheckCircle2, MapPin, Shield, Wifi, Server, Unlock } from "lucide-react";

const UFS = [
  "AC","AL","AM","AP","BA","CE","DF","ES","GO","MA","MG","MS","MT",
  "PA","PB","PE","PI","PR","RJ","RN","RO","RR","RS","SC","SE","SP","TO",
];

// Fases exibidas na tela de ativação
const FASES = [
  { icon: Wifi,   texto: "Conectando ao servidor Mega APS…" },
  { icon: Server, texto: "Registrando instalação no servidor…" },
  { icon: Shield, texto: "Criando licença de avaliação (30 dias)…" },
  { icon: Unlock, texto: "Validando e liberando acesso…" },
];

// Tela animada enquanto aguarda o servidor liberar a licença
function TelaAtivacao({ cidade, onAtivado }: { cidade: string; onAtivado: () => void }) {
  const [faseIdx, setFaseIdx] = useState(0);
  const [ok, setOk] = useState(false);
  const [tentativas, setTentativas] = useState(0);
  const [erro, setErro] = useState<string | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const faseTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // Avança frase a cada 2.5s (independente da resposta)
  useEffect(() => {
    faseTimerRef.current = setInterval(() => {
      setFaseIdx(i => Math.min(i + 1, FASES.length - 1));
    }, 2500);
    return () => { if (faseTimerRef.current) clearInterval(faseTimerRef.current); };
  }, []);

  // Polling a cada 4s — aguarda valido: true
  useEffect(() => {
    const verificar = async () => {
      try {
        const r = await fetch("/api/licenca/revalidar", { method: "POST" });
        const d = await r.json();
        setTentativas(t => t + 1);
        if (d.valido === true) {
          setOk(true);
          if (intervalRef.current) clearInterval(intervalRef.current);
          if (faseTimerRef.current) clearInterval(faseTimerRef.current);
          setFaseIdx(FASES.length - 1);
          setTimeout(onAtivado, 1800);
        }
      } catch {
        // ignora erros de rede, continua tentando
      }
    };

    verificar(); // primeira tentativa imediata
    intervalRef.current = setInterval(verificar, 4000);
    return () => { if (intervalRef.current) clearInterval(intervalRef.current); };
  }, [onAtivado]);

  // Após 90s sem ativar, mostra opção de continuar mesmo assim
  useEffect(() => {
    if (tentativas > 22) {
      setErro("O servidor demorou mais que o esperado. Você pode continuar — a licença será ativada em segundo plano.");
    }
  }, [tentativas]);

  const fase = FASES[faseIdx];
  const Icone = fase.icon;

  return (
    <div className="min-h-screen bg-gradient-to-br from-brand-900 via-brand-800 to-slate-900 flex items-center justify-center p-4">
      <div className="text-center max-w-sm w-full">

        {/* Ícone central animado */}
        <div className="relative inline-flex items-center justify-center mb-8">
          <div className={`absolute h-32 w-32 rounded-full border-2 ${ok ? "border-emerald-400" : "border-brand-400"} opacity-20 animate-ping`} />
          <div className={`absolute h-24 w-24 rounded-full border ${ok ? "border-emerald-400" : "border-brand-300"} opacity-30 animate-pulse`} />
          <div className={`relative h-20 w-20 rounded-2xl flex items-center justify-center shadow-2xl transition-colors duration-700 ${ok ? "bg-emerald-500" : "bg-brand-600"}`}>
            {ok
              ? <CheckCircle2 className="h-10 w-10 text-white" />
              : <Icone className="h-10 w-10 text-white" />
            }
          </div>
        </div>

        {/* Título */}
        <h1 className="text-2xl font-bold text-white mb-1">
          {ok ? "Acesso liberado!" : "Ativando Mega APS"}
        </h1>
        <p className="text-brand-200 text-sm mb-2">
          {ok ? `Bem-vindo, ${cidade}` : cidade}
        </p>

        {/* Frase da fase atual */}
        <p className={`text-sm font-medium mb-8 transition-all duration-500 ${ok ? "text-emerald-300" : "text-brand-100"}`}>
          {ok ? "Licença de avaliação criada com sucesso." : fase.texto}
        </p>

        {/* Barra de progresso das fases */}
        <div className="flex gap-2 justify-center mb-8">
          {FASES.map((_, i) => (
            <div
              key={i}
              className={`h-1.5 rounded-full transition-all duration-700 ${
                ok ? "bg-emerald-400 w-8"
                : i < faseIdx ? "bg-brand-300 w-8"
                : i === faseIdx ? "bg-white w-8 animate-pulse"
                : "bg-brand-700 w-4"
              }`}
            />
          ))}
        </div>

        {/* Spinner ou check */}
        {!ok && <Loader2 className="h-5 w-5 text-brand-300 animate-spin mx-auto mb-6" />}

        {/* Tentativas (debug sutil) */}
        {!ok && tentativas > 0 && (
          <p className="text-brand-600 text-[11px]">
            Verificando… tentativa {tentativas}
          </p>
        )}

        {/* Timeout — opção de continuar */}
        {erro && !ok && (
          <div className="mt-6 bg-brand-800/60 border border-brand-600 rounded-lg p-4">
            <p className="text-brand-200 text-xs mb-3">{erro}</p>
            <button
              onClick={onAtivado}
              className="bg-white text-brand-800 px-4 py-2 rounded-lg text-sm font-medium hover:bg-brand-50"
            >
              Continuar mesmo assim
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default function PrimeiroAcesso() {
  const nav = useNavigate();
  const qc = useQueryClient();
  const [detectado, setDetectado] = useState(false);
  const [carregando, setCarregando] = useState(true);
  const [ativando, setAtivando] = useState(false);  // true = mostra TelaAtivacao
  const [nomeCidade, setNomeCidade] = useState("");
  const [form, setForm] = useState({
    ibge: "",
    cidade: "",
    uf: "",
    cliente_nome: "",
    email_contato: "",
    telefone: "",
    nome_secretario: "",
    responsavel_instalacao: "",
  });
  const [saving, setSaving] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [sucesso, setSucesso] = useState(false);

  const set = (k: string, v: string) => setForm(f => ({ ...f, [k]: v }));

  useEffect(() => {
    fetch("/api/licenca/status")
      .then(r => r.json())
      .then(d => {
        if (d.setup_completo) { nav("/", { replace: true }); return; }
        if (d.ibge && d.ibge !== "0000000") {
          setDetectado(true);
          setForm(f => ({
            ...f,
            ibge: d.ibge || "",
            cidade: d.cidade || "",
            uf: d.uf || "",
            cliente_nome: d.cidade ? `SMS ${d.cidade}${d.uf ? `/${d.uf}` : ""}` : "",
          }));
        }
      })
      .finally(() => setCarregando(false));
  }, [nav]);

  function handleCidadeUf(campo: "cidade" | "uf", valor: string) {
    setForm(f => {
      const cidade = campo === "cidade" ? valor : f.cidade;
      const uf = campo === "uf" ? valor : f.uf;
      const nomeAuto = f.cliente_nome === "" || f.cliente_nome.startsWith("SMS ");
      return {
        ...f,
        [campo]: valor,
        cliente_nome: nomeAuto && cidade ? `SMS ${cidade}${uf ? `/${uf}` : ""}` : f.cliente_nome,
      };
    });
  }

  async function salvar(e: React.FormEvent) {
    e.preventDefault();
    setErro(null);
    if (!form.ibge || form.ibge.length < 6) {
      setErro("Informe o código IBGE do município (mínimo 6 dígitos).");
      return;
    }
    setSaving(true);
    try {
      const r = await fetch("/api/licenca/registrar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Erro ao registrar");
      // Entra na tela de ativação animada — aguarda servidor liberar licença
      setNomeCidade(form.cidade || form.cliente_nome);
      await qc.invalidateQueries({ queryKey: ["licenca-check"] });
      setAtivando(true);
    } catch (e: any) {
      setErro(e.message);
    } finally {
      setSaving(false);
    }
  }

  if (carregando) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    );
  }

  if (ativando) {
    return (
      <TelaAtivacao
        cidade={nomeCidade}
        onAtivado={async () => {
          await qc.invalidateQueries({ queryKey: ["licenca-check"] });
          nav("/", { replace: true });
        }}
      />
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-brand-50 to-slate-100 flex items-center justify-center p-4">
      <div className="w-full max-w-lg">

        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center h-16 w-16 rounded-2xl bg-brand-600 text-white mb-4">
            <ClipboardCheck className="h-8 w-8" />
          </div>
          <h1 className="text-2xl font-bold text-slate-900">Bem-vindo ao Mega APS</h1>
          <p className="text-slate-500 mt-1 text-sm">
            Preencha os dados do município para ativar o período gratuito de 30 dias.
          </p>
        </div>

        <form onSubmit={salvar} className="bg-white border border-slate-200 rounded-xl shadow-sm p-6 space-y-4">

          <div className="flex items-center gap-2 pb-1 border-b border-slate-100">
            <MapPin className="h-4 w-4 text-brand-600" />
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Dados do Município</span>
            {detectado && (
              <span className="ml-auto text-[11px] text-emerald-600 flex items-center gap-1">
                <CheckCircle2 className="h-3 w-3" /> Detectado automaticamente
              </span>
            )}
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Código IBGE *</label>
              <input
                value={form.ibge}
                onChange={e => set("ibge", e.target.value.replace(/\D/g, "").slice(0, 7))}
                required
                placeholder="1200013"
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">UF *</label>
              <select
                value={form.uf}
                onChange={e => handleCidadeUf("uf", e.target.value)}
                required
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 bg-white"
              >
                <option value="">Selecione</option>
                {UFS.map(u => <option key={u} value={u}>{u}</option>)}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Nome do Município *</label>
            <input
              value={form.cidade}
              onChange={e => handleCidadeUf("cidade", e.target.value)}
              required
              placeholder="Ipixuna"
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          <div className="flex items-center gap-2 pt-1 pb-1 border-b border-slate-100">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Dados de Contato</span>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Nome do Cliente / Secretaria *</label>
            <input
              value={form.cliente_nome}
              onChange={e => set("cliente_nome", e.target.value)}
              required
              placeholder="SMS Ipixuna/AM"
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">E-mail de contato *</label>
              <input
                type="email"
                value={form.email_contato}
                onChange={e => set("email_contato", e.target.value)}
                required
                placeholder="saude@municipio.gov.br"
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">Telefone</label>
              <input
                value={form.telefone}
                onChange={e => set("telefone", e.target.value)}
                placeholder="(97) 98411-0000"
                className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Secretário(a) de Saúde</label>
            <input
              value={form.nome_secretario}
              onChange={e => set("nome_secretario", e.target.value)}
              placeholder="Nome completo do(a) secretário(a)"
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">Responsável pela instalação</label>
            <input
              value={form.responsavel_instalacao}
              onChange={e => set("responsavel_instalacao", e.target.value)}
              placeholder="Nome + contato do técnico responsável"
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          {erro && (
            <div className="bg-rose-50 border border-rose-200 rounded-lg p-3 text-sm text-rose-700 flex items-start gap-2">
              <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />{erro}
            </div>
          )}

          <button
            type="submit"
            disabled={saving}
            className="w-full bg-brand-600 hover:bg-brand-700 disabled:opacity-60 text-white py-2.5 rounded-lg font-medium text-sm flex items-center justify-center gap-2 transition-colors"
          >
            {saving && <Loader2 className="h-4 w-4 animate-spin" />}
            {saving ? "Enviando..." : "Ativar sistema — período gratuito de 30 dias"}
          </button>

          <p className="text-[11px] text-slate-400 text-center">
            Estes dados são enviados ao servidor Mega APS para ativação do período de avaliação.
          </p>
        </form>
      </div>
    </div>
  );
}
