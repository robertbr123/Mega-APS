import { useParams, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { api } from "@/lib/api";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { fmtDate, fmtInt, formatCNS, formatCPF, calcAge, cn } from "@/lib/utils";
import { ArrowLeft, User, Phone, MapPin, Users as UsersIcon,
  Stethoscope, HeartPulse, Syringe, FlaskConical, Home, Baby } from "lucide-react";

type Tab = "atendimentos" | "condicoes" | "exames" | "procedimentos" | "vacinas" | "visitas" | "gestacao";

export default function PacienteFicha() {
  const { id = "0" } = useParams();
  const nav = useNavigate();
  const [tab, setTab] = useState<Tab>("atendimentos");

  const { data, isLoading, error } = useQuery({
    queryKey: ["pac", id],
    queryFn: () => api.pacPerfil(Number(id)),
  });

  if (isLoading) return <div className="text-slate-400">Carregando ficha...</div>;
  if (error) return <div className="text-rose-600">Erro: {(error as Error).message}</div>;
  if (!data) return <div>Paciente não encontrado.</div>;

  const age = calcAge(data.dt_nascimento);

  const tabs: { id: Tab; label: string; icon: any; count: number }[] = [
    { id: "atendimentos",  label: "Atendimentos",  icon: Stethoscope, count: data.atendimentos.length },
    { id: "condicoes",     label: "Condições",     icon: HeartPulse,  count: data.condicoes.length },
    { id: "exames",        label: "Exames",        icon: FlaskConical, count: data.exames.length },
    { id: "procedimentos", label: "Procedimentos", icon: Stethoscope, count: data.procedimentos.length },
    { id: "vacinas",       label: "Vacinas",       icon: Syringe,     count: data.vacinas.length },
    { id: "visitas",       label: "Visitas",       icon: Home,        count: data.visitas.length },
    { id: "gestacao",      label: "Gestação",      icon: Baby,        count: data.gestacao.length },
  ];

  return (
    <div className="space-y-4">
      <button onClick={() => nav(-1)} className="inline-flex items-center gap-1 text-sm text-slate-600 hover:text-brand-600">
        <ArrowLeft className="h-4 w-4" /> Voltar
      </button>

      {/* Header paciente */}
      <Card>
        <CardBody className="flex flex-wrap gap-6 items-start">
          <div className="h-20 w-20 rounded-full bg-brand-100 text-brand-700 grid place-items-center">
            <User className="h-9 w-9" />
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h1 className="text-2xl font-semibold">{data.no_cidadao || <em className="text-rose-500">Sem nome</em>}</h1>
              {data.no_social_cidadao && <span className="text-sm text-slate-500">({data.no_social_cidadao})</span>}
              {data.st_faleceu === 1 && <Badge variant="danger">falecido</Badge>}
              {data.ds_sexo && <Badge variant="neutral">{data.ds_sexo}</Badge>}
              {age != null && <Badge variant="info">{age} anos</Badge>}
            </div>
            <div className="mt-3 grid grid-cols-1 md:grid-cols-3 gap-x-6 gap-y-1 text-sm">
              <InfoRow label="Data de nascimento" value={fmtDate(data.dt_nascimento)} />
              <InfoRow label="CNS" value={formatCNS(data.nu_cns)} mono />
              <InfoRow label="CPF" value={formatCPF(data.nu_cpf)} mono />
              <InfoRow label="Telefone" value={data.nu_telefone_celular || "—"} icon={Phone} />
              <InfoRow label="UBS" value={data.no_unidade_saude || "—"} icon={MapPin} />
              <InfoRow label="Equipe" value={data.no_equipe || "—"} icon={UsersIcon} />
            </div>
          </div>
        </CardBody>
      </Card>

      {/* Tabs */}
      <div className="flex flex-wrap gap-1 border-b border-slate-200">
        {tabs.map(({ id: tid, label, icon: Icon, count }) => (
          <button key={tid} onClick={() => setTab(tid)}
            className={cn(
              "inline-flex items-center gap-2 px-3 py-2 text-sm border-b-2 -mb-px transition-colors",
              tab === tid ? "border-brand-600 text-brand-700" : "border-transparent text-slate-500 hover:text-slate-800",
            )}>
            <Icon className="h-4 w-4" /> {label}
            <span className="text-xs rounded-full bg-slate-100 px-1.5 py-0.5">{count}</span>
          </button>
        ))}
      </div>

      <div>
        {tab === "atendimentos" && <Atendimentos list={data.atendimentos} />}
        {tab === "condicoes" && <Condicoes list={data.condicoes} />}
        {tab === "exames" && <Exames list={data.exames} />}
        {tab === "procedimentos" && <Procedimentos list={data.procedimentos} />}
        {tab === "vacinas" && <Vacinas list={data.vacinas} />}
        {tab === "visitas" && <Visitas list={data.visitas} />}
        {tab === "gestacao" && <Gestacao list={data.gestacao} />}
      </div>
    </div>
  );
}

function InfoRow({ label, value, mono, icon: Icon }: { label: string; value: React.ReactNode; mono?: boolean; icon?: any }) {
  return (
    <div className="flex items-baseline gap-2">
      <span className="text-xs text-slate-500 min-w-[88px]">{label}</span>
      <span className={cn("text-slate-700", mono && "tabular-nums text-sm")}>
        {Icon && <Icon className="inline h-3 w-3 mr-1 text-slate-400" />}
        {value}
      </span>
    </div>
  );
}

function TimelineCard({ list, render, empty }: { list: any[]; render: (item: any, i: number) => React.ReactNode; empty: string }) {
  if (!list.length) return <Card><CardBody className="text-center text-slate-400 py-8">{empty}</CardBody></Card>;
  return (
    <Card>
      <CardBody className="p-0">
        <ul className="divide-y divide-slate-100">
          {list.map((item, i) => <li key={i} className="px-4 py-3">{render(item, i)}</li>)}
        </ul>
      </CardBody>
    </Card>
  );
}

function Atendimentos({ list }: { list: any[] }) {
  return <TimelineCard list={list} empty="Sem atendimentos registrados." render={(a) => (
    <div className="flex items-baseline gap-3">
      <div className="text-sm font-medium tabular-nums w-24">{fmtDate(a.data)}</div>
      <div className="flex-1">
        <div className="font-medium">{a.no_profissional || "—"}</div>
        <div className="text-xs text-slate-500">
          {a.no_cbo || "—"} {a.no_unidade_saude && ` · ${a.no_unidade_saude}`}
          {a.ig_semanas != null && <Badge variant="info" className="ml-2">IG {a.ig_semanas} sem</Badge>}
          {a.nu_peso && <span className="ml-2">peso {a.nu_peso}kg</span>}
          {a.nu_altura && <span className="ml-2">alt {a.nu_altura}cm</span>}
        </div>
      </div>
    </div>
  )} />;
}

function Condicoes({ list }: { list: any[] }) {
  return <TimelineCard list={list} empty="Sem condições registradas." render={(c) => (
    <div className="flex items-baseline gap-3">
      <div className="text-sm tabular-nums w-24">{fmtDate(c.data)}</div>
      <div className="flex-1">
        {c.nu_ciap && <Badge variant="info">CIAP {c.nu_ciap}</Badge>}
        {c.nu_cid && <Badge variant="neutral" className="ml-1">CID {c.nu_cid}</Badge>}
        <span className="ml-2 font-medium">{c.no_ciap || c.no_cid || "—"}</span>
        {c.ds_situacao_problema && <span className="ml-2 text-xs text-slate-500">({c.ds_situacao_problema})</span>}
      </div>
    </div>
  )} />;
}

function Exames({ list }: { list: any[] }) {
  return <TimelineCard list={list} empty="Sem exames registrados." render={(e) => (
    <div className="flex items-baseline gap-3">
      <div className="text-sm tabular-nums w-24">{fmtDate(e.dt_resultado || e.dt_realizacao || e.dt_solicitacao)}</div>
      <div className="flex-1">
        <div className="font-medium">{e.ds_proced}</div>
        <div className="text-xs text-slate-500">
          Solicitado {fmtDate(e.dt_solicitacao)} · Realizado {fmtDate(e.dt_realizacao)} · Resultado {fmtDate(e.dt_resultado)}
          {e.nu_resultado_valor != null && <span className="ml-2 font-medium text-slate-700">= {e.nu_resultado_valor}</span>}
        </div>
      </div>
    </div>
  )} />;
}

function Procedimentos({ list }: { list: any[] }) {
  return <TimelineCard list={list} empty="Sem procedimentos registrados." render={(p) => (
    <div className="flex items-baseline gap-3">
      <div className="text-sm tabular-nums w-24">{fmtDate(p.data)}</div>
      <div className="flex-1">
        <span className="text-xs text-slate-500 mr-1">{p.co_proced}</span>
        <span className="font-medium">{p.ds_proced}</span>
      </div>
    </div>
  )} />;
}

function Vacinas({ list }: { list: any[] }) {
  return <TimelineCard list={list} empty="Sem vacinas registradas." render={(v) => (
    <div className="flex items-baseline gap-3">
      <div className="text-sm tabular-nums w-24">{fmtDate(v.data)}</div>
      <div className="flex-1">
        <span className="font-medium">{v.vacina}</span>
        <span className="ml-2 text-xs text-slate-500">{v.dose} · {v.estrategia}</span>
      </div>
    </div>
  )} />;
}

function Visitas({ list }: { list: any[] }) {
  return <TimelineCard list={list} empty="Sem visitas registradas." render={(v) => (
    <div className="flex items-baseline gap-3">
      <div className="text-sm tabular-nums w-24">{fmtDate(v.data)}</div>
      <div className="flex-1">
        <span className="font-medium">{v.no_profissional || "—"}</span>
        {v.nu_micro_area && <span className="ml-2 text-xs text-slate-500">microárea {v.nu_micro_area}</span>}
      </div>
    </div>
  )} />;
}

function Gestacao({ list }: { list: any[] }) {
  if (!list.length) return <Card><CardBody className="text-center text-slate-400 py-8">Sem gestações registradas.</CardBody></Card>;
  return (
    <div className="space-y-3">
      {list.map((g, i) => (
        <Card key={i}>
          <CardHeader title={`Gestação iniciada em ${fmtDate(g.dt_inicio_gestacao)}`}
            right={<Badge variant={g.dt_fim_puerperio ? "neutral" : "success"}>{g.dt_fim_puerperio ? "concluída" : "ativa"}</Badge>} />
          <CardBody>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3 text-sm">
              <InfoRow label="DUM (FAI)" value={fmtDate(g.dt_fai_dum)} />
              <InfoRow label="IG atual" value={g.nu_idade_gestacional ? `${g.nu_idade_gestacional} sem` : "—"} />
              <InfoRow label="Início puerpério" value={fmtDate(g.dt_inicio_puerperio)} />
              <InfoRow label="Fim puerpério" value={fmtDate(g.dt_fim_puerperio)} />
              <InfoRow label="Últ. FAI pré-natal" value={fmtDate(g.dt_ultima_fai_pre_natal)} />
              <InfoRow label="Últ. odonto" value={fmtDate(g.ultima_odonto)} />
              <InfoRow label="VDRL solicitado" value={g.st_solicitacao_vdrl === 1 ? "sim" : "não"} />
              <InfoRow label="VDRL avaliado" value={g.st_avaliacao_vdrl === 1 ? "sim" : "não"} />
            </div>
          </CardBody>
        </Card>
      ))}
    </div>
  );
}
