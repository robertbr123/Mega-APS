import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { api } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import {
  Heart, Activity, Users, MapPin, FileText, Award, CheckCircle2, ArrowRight, ArrowLeft,
  Stethoscope, Briefcase, HeartPulse, Smile, Clipboard, UsersRound, Shield,
} from "lucide-react";

const PAGES = [
  {
    icone: Heart,
    titulo: "Bem-vindo(a) ao Mega APS",
    desc: "Painel integrado de gestão da Atenção Primária à Saúde (APS).",
    conteudo: [
      { h: "O que é?",
        p: "Painel que lê os dados do e-SUS APS (PostgreSQL do PEC) e calcula automaticamente os indicadores do Previne Brasil (ISF), o novo Componente Qualidade (SIAPS/2025), relatórios de produção (BPA), análise de cadastro e muito mais." },
      { h: "Por que usar?",
        p: "Acompanhe os 7 indicadores do ISF em tempo real, veja listas nominais (quem está pendente), planeje a busca ativa e simule o repasse financeiro do Previne Brasil." },
    ],
  },
  {
    icone: Award,
    titulo: "ISF — Previne Brasil",
    desc: "Os 7 indicadores oficiais do pagamento por desempenho (Portaria GM/MS 3.222/2019).",
    conteudo: [
      { h: "ISF-1 a ISF-7",
        p: "Pré-natal (6 consultas), Sífilis/HIV, Saúde bucal gestante, Vacina polio+penta, Citopatológico, Hipertensão (PA aferida) e Diabetes (HbA1c)." },
      { h: "Nota final do quadrimestre",
        p: "O sistema calcula o ISF final (0-10) como média das notas dos 7 indicadores. Cada indicador vira nota 10 quando atinge a meta." },
      { h: "Lista nominal + busca ativa",
        p: "Clique em qualquer indicador para ver os pacientes pendentes, filtrar por equipe/UBS e exportar PDF para a agenda dos ACS." },
    ],
  },
  {
    icone: Activity,
    titulo: "Componente Qualidade (SIAPS)",
    desc: "Novo modelo SIAPS/2025: mais 15 indicadores em 3 blocos.",
    conteudo: [
      { h: "Qualidade eSF/eAP (C1-C7)",
        p: "Cuidado a gestantes, crianças, hipertensos, diabéticos, idosos e mulheres. Sistema de pontuação (0-100 pts/pessoa)." },
      { h: "Saúde Bucal (B1-B6)",
        p: "Indicadores específicos das equipes de Saúde Bucal." },
      { h: "eMulti e Vínculo",
        p: "M1-M2 (Equipes Multiprofissionais) e V1-V3 (acompanhamento territorial)." },
    ],
  },
  {
    icone: Users,
    titulo: "Território, Pacientes e Relatórios",
    desc: "Ferramentas além dos indicadores.",
    conteudo: [
      { h: "Busca de pacientes",
        p: "Pesquise por nome/CNS/CPF. Veja ficha completa com histórico, indicadores, medicamentos e encaminhamentos." },
      { h: "Território e mapa de visitas",
        p: "Veja UBS, equipes, microáreas, ACS e famílias. Mapa GPS das visitas domiciliares dos últimos meses." },
      { h: "BPA e financeiro",
        p: "Consolidado de produção por profissional/UBS (BP2-BP7). Simulador do repasse Previne Brasil." },
      { h: "Programas especiais",
        p: "Bolsa Família (condicionalidades), PSE (Saúde na Escola), Atenção Domiciliar, Idoso (IVCF), SISVAN." },
    ],
  },
  {
    icone: Shield,
    titulo: "Seu perfil e o que você pode fazer",
    desc: "O sistema tem 7 perfis diferentes com permissões específicas.",
    conteudo: [
      { h: "Usuários comuns",
        p: "Profissionais (médicos, enfermeiros, odonto, tec) veem apenas os dados da SUA equipe/UBS. ACS veem a microárea deles." },
      { h: "Gestor",
        p: "Vê todos os dados do município, rankings entre equipes, simulador financeiro e relatórios consolidados." },
      { h: "Admin",
        p: "Acesso total: gerencia usuários, perfis, configurações, auditoria e views materializadas." },
    ],
  },
];

const PERFIL_ICON: Record<string, any> = {
  admin: Shield, gestor: Briefcase, medico: Stethoscope, enfermeiro: HeartPulse,
  odonto: Smile, tecnico: Clipboard, acs: UsersRound,
};
const PERFIL_NOME: Record<string, string> = {
  admin: "Administrador", gestor: "Gestor(a) Municipal", medico: "Médico(a)",
  enfermeiro: "Enfermeiro(a)", odonto: "Cirurgião-Dentista",
  tecnico: "Técnico(a) de Enfermagem", acs: "Agente Comunitário (ACS)",
};

export default function BemVindo() {
  const { user } = useAuth();
  const nav = useNavigate();
  const [pagina, setPagina] = useState(0);
  const [saving, setSaving] = useState(false);

  if (!user) return null;

  const total = PAGES.length;
  const page = PAGES[pagina];
  const Icon = page.icone;
  const UserIcon = PERFIL_ICON[user.role] ?? Shield;

  async function finalizar() {
    setSaving(true);
    try {
      await api.completarOnboard();
      // Atualiza o user no localStorage
      const stored = JSON.parse(localStorage.getItem("esus.user") || "null");
      if (stored) {
        stored.onboarded = 1;
        localStorage.setItem("esus.user", JSON.stringify(stored));
      }
      nav("/", { replace: true });
      window.location.reload();
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="min-h-[calc(100vh-3rem)] flex items-center justify-center p-4">
      <div className="w-full max-w-3xl">
        <Card className="overflow-hidden shadow-xl">
          {/* Header */}
          <div className="bg-gradient-to-br from-brand-600 to-brand-800 p-6 text-white">
            <div className="flex items-center gap-4">
              <div className="h-14 w-14 rounded-full bg-white/10 flex items-center justify-center">
                <Icon className="h-7 w-7" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="text-xs text-white/70 uppercase tracking-wide">Passo {pagina + 1} de {total}</div>
                <h1 className="text-2xl font-bold">{page.titulo}</h1>
                <p className="text-white/80 text-sm">{page.desc}</p>
              </div>
            </div>
            {/* progress */}
            <div className="mt-4 bg-white/10 rounded-full h-1.5 overflow-hidden">
              <div className="h-full bg-white transition-all duration-300"
                style={{ width: `${((pagina + 1) / total) * 100}%` }} />
            </div>
          </div>

          {/* Body */}
          <div className="p-6 space-y-5">
            {/* caixa com perfil do usuário, só na página 5 */}
            {pagina === 4 && (
              <Card className="p-4 border-brand-200 bg-brand-50">
                <div className="flex items-center gap-3">
                  <UserIcon className="h-6 w-6 text-brand-700" />
                  <div>
                    <div className="text-xs text-brand-700 uppercase tracking-wide font-medium">Seu perfil</div>
                    <div className="font-semibold text-brand-900">{PERFIL_NOME[user.role]}</div>
                    <div className="text-xs text-brand-800 mt-0.5">
                      {user.cnes && <>UBS {user.cnes} · </>}
                      {user.equipe_ine && <>Equipe {user.equipe_ine} · </>}
                      {user.microarea && <>Microárea {user.microarea}</>}
                    </div>
                  </div>
                </div>
              </Card>
            )}

            {page.conteudo.map((c, i) => (
              <div key={i} className="flex gap-3">
                <CheckCircle2 className="h-5 w-5 text-emerald-500 shrink-0 mt-0.5" />
                <div>
                  <h3 className="font-semibold text-slate-800">{c.h}</h3>
                  <p className="text-sm text-slate-600 mt-0.5">{c.p}</p>
                </div>
              </div>
            ))}
          </div>

          {/* Footer */}
          <div className="px-6 py-4 bg-slate-50 border-t border-slate-200 flex justify-between items-center">
            <button
              onClick={() => setPagina(Math.max(0, pagina - 1))}
              disabled={pagina === 0}
              className="text-slate-600 hover:text-slate-900 disabled:opacity-40 text-sm flex items-center gap-1"
            >
              <ArrowLeft className="h-4 w-4" /> Voltar
            </button>

            <div className="flex items-center gap-2">
              {PAGES.map((_, i) => (
                <button
                  key={i}
                  onClick={() => setPagina(i)}
                  className={`h-1.5 rounded-full transition-all ${
                    i === pagina ? "w-6 bg-brand-600" : "w-1.5 bg-slate-300 hover:bg-slate-400"
                  }`}
                />
              ))}
            </div>

            {pagina < total - 1 ? (
              <button
                onClick={() => setPagina(pagina + 1)}
                className="bg-brand-600 hover:bg-brand-700 text-white px-4 py-2 rounded-md flex items-center gap-2 text-sm font-medium"
              >
                Próximo <ArrowRight className="h-4 w-4" />
              </button>
            ) : (
              <button
                onClick={finalizar}
                disabled={saving}
                className="bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded-md flex items-center gap-2 text-sm font-medium disabled:opacity-60"
              >
                {saving ? "Salvando..." : "Começar a usar"} <CheckCircle2 className="h-4 w-4" />
              </button>
            )}
          </div>
        </Card>

        <div className="text-center mt-4">
          <button
            onClick={finalizar}
            disabled={saving}
            className="text-xs text-slate-500 hover:text-slate-700"
          >
            Pular tour
          </button>
        </div>
      </div>
    </div>
  );
}
