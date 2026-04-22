import { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { ClipboardCheck, Loader2, AlertCircle, CheckCircle2, MapPin, Shield, Wifi, Server, Unlock, Search } from "lucide-react";

// Fases exibidas na tela de ativação
const FASES = [
  { icon: Wifi,   texto: "Conectando ao servidor Mega APS…" },
  { icon: Server, texto: "Registrando instalação no servidor…" },
  { icon: Shield, texto: "Criando licença de avaliação (30 dias)…" },
  { icon: Unlock, texto: "Validando e liberando acesso…" },
];

// ----------------------------------------------------------------
// Máscara de telefone: (XX) XXXXX-XXXX ou (XX) XXXX-XXXX
// ----------------------------------------------------------------
function mascaraTelefone(valor: string): string {
  const nums = valor.replace(/\D/g, "").slice(0, 11);
  if (nums.length <= 2) return nums.length ? `(${nums}` : "";
  if (nums.length <= 6) return `(${nums.slice(0,2)}) ${nums.slice(2)}`;
  if (nums.length <= 10) return `(${nums.slice(0,2)}) ${nums.slice(2,6)}-${nums.slice(6)}`;
  return `(${nums.slice(0,2)}) ${nums.slice(2,7)}-${nums.slice(7)}`;
}

// ----------------------------------------------------------------
// Tela de ativação animada
// ----------------------------------------------------------------
function TelaAtivacao({ cidade, onAtivado }: { cidade: string; onAtivado: () => void }) {
  const [faseIdx, setFaseIdx] = useState(0);
  const [ok, setOk] = useState(false);
  const [tentativas, setTentativas] = useState(0);
  const [erro, setErro] = useState<string | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const faseTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    faseTimerRef.current = setInterval(() => {
      setFaseIdx(i => Math.min(i + 1, FASES.length - 1));
    }, 2500);
    return () => { if (faseTimerRef.current) clearInterval(faseTimerRef.current); };
  }, []);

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
      } catch { /* ignora */ }
    };
    verificar();
    intervalRef.current = setInterval(verificar, 4000);
    return () => { if (intervalRef.current) clearInterval(intervalRef.current); };
  }, [onAtivado]);

  useEffect(() => {
    if (tentativas > 22) setErro("O servidor demorou mais que o esperado. Você pode continuar — a licença será ativada em segundo plano.");
  }, [tentativas]);

  const fase = FASES[faseIdx];
  const Icone = fase.icon;

  return (
    <div className="min-h-screen bg-gradient-to-br from-brand-900 via-brand-800 to-slate-900 flex items-center justify-center p-4">
      <div className="text-center max-w-sm w-full">
        <div className="relative inline-flex items-center justify-center mb-8">
          <div className={`absolute h-32 w-32 rounded-full border-2 ${ok ? "border-emerald-400" : "border-brand-400"} opacity-20 animate-ping`} />
          <div className={`absolute h-24 w-24 rounded-full border ${ok ? "border-emerald-400" : "border-brand-300"} opacity-30 animate-pulse`} />
          <div className={`relative h-20 w-20 rounded-2xl flex items-center justify-center shadow-2xl transition-colors duration-700 ${ok ? "bg-emerald-500" : "bg-brand-600"}`}>
            {ok ? <CheckCircle2 className="h-10 w-10 text-white" /> : <Icone className="h-10 w-10 text-white" />}
          </div>
        </div>
        <h1 className="text-2xl font-bold text-white mb-1">{ok ? "Acesso liberado!" : "Ativando Mega APS"}</h1>
        <p className="text-brand-200 text-sm mb-2">{ok ? `Bem-vindo, ${cidade}` : cidade}</p>
        <p className={`text-sm font-medium mb-8 transition-all duration-500 ${ok ? "text-emerald-300" : "text-brand-100"}`}>
          {ok ? "Licença de avaliação criada com sucesso." : fase.texto}
        </p>
        <div className="flex gap-2 justify-center mb-8">
          {FASES.map((_, i) => (
            <div key={i} className={`h-1.5 rounded-full transition-all duration-700 ${
              ok ? "bg-emerald-400 w-8" : i < faseIdx ? "bg-brand-300 w-8" : i === faseIdx ? "bg-white w-8 animate-pulse" : "bg-brand-700 w-4"
            }`} />
          ))}
        </div>
        {!ok && <Loader2 className="h-5 w-5 text-brand-300 animate-spin mx-auto mb-6" />}
        {!ok && tentativas > 0 && <p className="text-brand-600 text-[11px]">Verificando… tentativa {tentativas}</p>}
        {erro && !ok && (
          <div className="mt-6 bg-brand-800/60 border border-brand-600 rounded-lg p-4">
            <p className="text-brand-200 text-xs mb-3">{erro}</p>
            <button onClick={onAtivado} className="bg-white text-brand-800 px-4 py-2 rounded-lg text-sm font-medium hover:bg-brand-50">
              Continuar mesmo assim
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

// ----------------------------------------------------------------
// Estado da validação IBGE
// ----------------------------------------------------------------
type IbgeStatus = "idle" | "buscando" | "valido" | "invalido";

interface IbgeMunicipio {
  nome: string;
  uf: string;
}

async function buscarMunicipioIBGE(codigo: string): Promise<IbgeMunicipio | null> {
  try {
    // Path param retorna o objeto do município diretamente, ou [] se não encontrado
    const r = await fetch(`https://servicodados.ibge.gov.br/api/v1/localidades/municipios/${codigo}`);
    if (!r.ok) return null;
    const data = await r.json();
    // Se retornou array vazio [], código não existe
    if (Array.isArray(data)) return null;
    if (!data || !data.nome) return null;
    const uf = data?.microrregiao?.mesorregiao?.UF?.sigla || "";
    return { nome: data.nome, uf };
  } catch {
    return null;
  }
}

// ----------------------------------------------------------------
// Tela principal
// ----------------------------------------------------------------
export default function PrimeiroAcesso() {
  const nav = useNavigate();
  const qc = useQueryClient();
  const [detectado, setDetectado] = useState(false);
  const [carregando, setCarregando] = useState(true);
  const [ativando, setAtivando] = useState(false);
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

  // Estado da validação IBGE
  const [ibgeStatus, setIbgeStatus] = useState<IbgeStatus>("idle");
  const [ibgeMsg, setIbgeMsg] = useState("");
  const ibgeTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const set = (k: string, v: string) => setForm(f => ({ ...f, [k]: v }));

  // ------- Detecta IBGE já cadastrado no estado local -------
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
          setIbgeStatus("valido");
          setIbgeMsg(d.cidade ? `${d.cidade}${d.uf ? ` / ${d.uf}` : ""}` : "");
        }
      })
      .finally(() => setCarregando(false));
  }, [nav]);

  // ------- Validação IBGE com debounce -------
  function handleIbgeChange(valor: string) {
    const nums = valor.replace(/\D/g, "").slice(0, 7);
    set("ibge", nums);
    setIbgeStatus("idle");
    setIbgeMsg("");

    if (ibgeTimerRef.current) clearTimeout(ibgeTimerRef.current);

    if (nums.length >= 6) {
      setIbgeStatus("buscando");
      ibgeTimerRef.current = setTimeout(async () => {
        const mun = await buscarMunicipioIBGE(nums);
        if (mun) {
          setIbgeStatus("valido");
          setIbgeMsg(`${mun.nome}${mun.uf ? ` / ${mun.uf}` : ""}`);
          // Auto-preenche cidade e UF se ainda estiverem vazios
          setForm(f => {
            const cidade = f.cidade || mun.nome;
            const uf = f.uf || mun.uf;
            const nomeAuto = !f.cliente_nome || f.cliente_nome.startsWith("SMS ");
            return {
              ...f,
              cidade,
              uf,
              cliente_nome: nomeAuto ? `SMS ${cidade}${uf ? `/${uf}` : ""}` : f.cliente_nome,
            };
          });
        } else {
          setIbgeStatus("invalido");
          setIbgeMsg("Código IBGE não encontrado. Verifique e tente novamente.");
        }
      }, 600);
    }
  }

  // ------- Auto-nome da secretaria -------
  function handleCidadeUf(campo: "cidade" | "uf", valor: string) {
    setForm(f => {
      const cidade = campo === "cidade" ? valor : f.cidade;
      const uf = campo === "uf" ? valor : f.uf;
      const nomeAuto = !f.cliente_nome || f.cliente_nome.startsWith("SMS ");
      return {
        ...f,
        [campo]: valor,
        cliente_nome: nomeAuto && cidade ? `SMS ${cidade}${uf ? `/${uf}` : ""}` : f.cliente_nome,
      };
    });
  }

  // ------- Submit -------
  async function salvar(e: React.FormEvent) {
    e.preventDefault();
    setErro(null);
    if (!form.ibge || form.ibge.length < 6) {
      setErro("Informe o código IBGE do município (mínimo 6 dígitos).");
      return;
    }
    if (ibgeStatus === "invalido") {
      setErro("O código IBGE informado não é válido. Corrija antes de continuar.");
      return;
    }
    if (ibgeStatus === "buscando") {
      setErro("Aguarde a validação do código IBGE.");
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
      setNomeCidade(form.cidade || form.cliente_nome);
      await qc.invalidateQueries({ queryKey: ["licenca-check"] });
      setAtivando(true);
    } catch (e: any) {
      setErro(e.message);
    } finally {
      setSaving(false);
    }
  }

  // ------- Loading / Ativação -------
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
          try {
            const r = await fetch("/api/auth/tem-usuarios");
            const d = await r.json();
            nav(d.tem_usuarios ? "/" : "/primeiro-usuario", { replace: true });
          } catch {
            nav("/", { replace: true });
          }
        }}
      />
    );
  }

  // ------- Formulário -------
  const ibgeBorda =
    ibgeStatus === "valido"   ? "border-emerald-400 focus:ring-emerald-400" :
    ibgeStatus === "invalido" ? "border-rose-400 focus:ring-rose-400" :
    "border-slate-300 focus:ring-brand-500";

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

          {/* Dados do município */}
          <div className="flex items-center gap-2 pb-1 border-b border-slate-100">
            <MapPin className="h-4 w-4 text-brand-600" />
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Dados do Município</span>
            {detectado && (
              <span className="ml-auto text-[11px] text-emerald-600 flex items-center gap-1">
                <CheckCircle2 className="h-3 w-3" /> Detectado automaticamente
              </span>
            )}
          </div>

          {/* IBGE */}
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Código IBGE *
            </label>
            <div className="relative">
              <input
                value={form.ibge}
                onChange={e => handleIbgeChange(e.target.value)}
                required
                placeholder="1200013"
                maxLength={7}
                className={`w-full rounded-lg border px-3 py-2.5 text-sm focus:outline-none focus:ring-2 pr-8 ${ibgeBorda}`}
              />
              <div className="absolute right-2.5 top-1/2 -translate-y-1/2">
                {ibgeStatus === "buscando" && <Loader2 className="h-4 w-4 animate-spin text-slate-400" />}
                {ibgeStatus === "valido"   && <CheckCircle2 className="h-4 w-4 text-emerald-500" />}
                {ibgeStatus === "invalido" && <AlertCircle className="h-4 w-4 text-rose-500" />}
                {ibgeStatus === "idle" && form.ibge.length < 6 && <Search className="h-4 w-4 text-slate-300" />}
              </div>
            </div>
            {ibgeStatus === "valido" && (
              <p className="text-xs text-emerald-600 mt-1 flex items-center gap-1">
                <CheckCircle2 className="h-3 w-3" /> Município confirmado: <b>{ibgeMsg}</b>
              </p>
            )}
            {ibgeStatus === "invalido" && (
              <p className="text-xs text-rose-600 mt-1 flex items-center gap-1">
                <AlertCircle className="h-3 w-3" /> {ibgeMsg}
              </p>
            )}
            {ibgeStatus === "idle" && form.ibge.length < 6 && form.ibge.length > 0 && (
              <p className="text-xs text-slate-400 mt-1">Digite ao menos 6 dígitos para validar.</p>
            )}
          </div>

          {/* Cidade e UF */}
          <div className="grid grid-cols-3 gap-4">
            <div className="col-span-2">
              <label className="block text-xs font-semibold text-slate-600 mb-1">Nome do Município *</label>
              <input
                value={form.cidade}
                onChange={e => handleCidadeUf("cidade", e.target.value)}
                required
                placeholder="Ipixuna"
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
                <option value="">UF</option>
                {["AC","AL","AM","AP","BA","CE","DF","ES","GO","MA","MG","MS","MT",
                  "PA","PB","PE","PI","PR","RJ","RN","RO","RR","RS","SC","SE","SP","TO"
                ].map(u => <option key={u} value={u}>{u}</option>)}
              </select>
            </div>
          </div>

          {/* Dados de contato */}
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
                type="tel"
                value={form.telefone}
                onChange={e => set("telefone", mascaraTelefone(e.target.value))}
                placeholder="(97) 98411-0000"
                maxLength={16}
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
            disabled={saving || ibgeStatus === "invalido" || ibgeStatus === "buscando"}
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
