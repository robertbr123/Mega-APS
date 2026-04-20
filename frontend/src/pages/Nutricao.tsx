import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ColumnDef } from "@tanstack/react-table";
import { usePeriodo, periodoIniFim } from "@/contexts/PeriodoContext";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable } from "@/components/ui/DataTable";
import { Badge } from "@/components/ui/Badge";
import { fmtInt, fmtPct, calcAge, formatCNS, cn } from "@/lib/utils";
import { Apple, Scale } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, PieChart, Pie } from "recharts";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

const CORES_IMC: Record<string, string> = {
  "Baixo peso": "#60a5fa",
  "Eutrofia": "#10b981",
  "Sobrepeso": "#f59e0b",
  "Obesidade I": "#f97316",
  "Obesidade II": "#ef4444",
  "Obesidade III": "#991b1b",
};

export default function Nutricao() {
  const { ano, quadrimestre } = usePeriodo();
  const { ini, fim } = periodoIniFim(ano, quadrimestre);

  const perfil = useQuery({ queryKey: ["nut", "perfil", ini, fim], queryFn: () => get<any>(`/sisvan/perfil?ini=${ini}&fim=${fim}`) });
  const obesos = useQuery({ queryKey: ["nut", "obesos", ini, fim], queryFn: () => get<any>(`/sisvan/obesidade?ini=${ini}&fim=${fim}`) });

  const classAd = perfil.data?.classificacao_adulto || {};
  const dadosPizza = Object.entries(classAd).map(([k, v]) => ({ name: k, value: v as number, fill: CORES_IMC[k] || "#94a3b8" }));
  const faixas = perfil.data?.por_faixa || {};
  const dadosBar = Object.entries(faixas).map(([k, v]) => ({ nome: k.replace("_", " "), qt: v as number }));

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <Apple className="h-6 w-6 text-emerald-600" /> Nutrição / SISVAN
        </h1>
        <p className="text-sm text-slate-500">Estado nutricional baseado em IMC + marcadores · {ini} → {fim}</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <Card><CardBody>
          <div className="text-xs text-slate-500">Avaliados (IMC)</div>
          <div className="text-2xl font-semibold">{fmtInt(perfil.data?.total_avaliados ?? 0)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Obesidade adultos</div>
          <div className="text-2xl font-semibold text-rose-600">{fmtPct(perfil.data?.obesidade?.adulto_20_59?.pct ?? 0)}</div>
          <div className="text-[10px] text-slate-400">{fmtInt(perfil.data?.obesidade?.adulto_20_59?.n)}/{fmtInt(perfil.data?.obesidade?.adulto_20_59?.total)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Obesidade escolar (5-19a)</div>
          <div className="text-2xl font-semibold text-amber-600">{fmtPct(perfil.data?.obesidade?.escolar_5_19?.pct ?? 0)}</div>
          <div className="text-[10px] text-slate-400">{fmtInt(perfil.data?.obesidade?.escolar_5_19?.n)}/{fmtInt(perfil.data?.obesidade?.escolar_5_19?.total)}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-xs text-slate-500">Fichas de consumo alimentar</div>
          <div className="text-2xl font-semibold">{fmtInt(obesos.data?.total ?? 0)}</div>
        </CardBody></Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <CardHeader title="Classificação IMC · Adultos e idosos" />
          <CardBody>
            <div className="h-60">
              <ResponsiveContainer>
                <PieChart>
                  <Pie data={dadosPizza} dataKey="value" outerRadius={90}
                    label={(e: any) => `${e.name}: ${e.value}`}>
                    {dadosPizza.map((d, i) => <Cell key={i} fill={d.fill} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </CardBody>
        </Card>
        <Card>
          <CardHeader title="Avaliados por faixa etária" />
          <CardBody>
            <div className="h-60">
              <ResponsiveContainer>
                <BarChart data={dadosBar}>
                  <XAxis dataKey="nome" tick={{ fontSize: 11 }} />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="qt" fill="#10b981" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardBody>
        </Card>
      </div>

      <Card>
        <CardHeader
          title={<span className="inline-flex items-center gap-2"><Scale className="h-4 w-4"/> Pacientes com obesidade (IMC ≥ 30)</span>}
          subtitle={`${obesos.data?.total ?? 0} pacientes ordenados por IMC descendente`}
        />
        <CardBody className="p-0">
          <DataTable compact
            columns={[
              { accessorKey: "no_cidadao", header: "Paciente",
                cell: ({ row }) => <Link to={`/pacientes/${row.original.id}`} className="font-medium hover:text-brand-700 hover:underline">{row.original.no_cidadao || "—"}</Link> },
              { accessorKey: "dt_nascimento", header: "Idade", cell: c => { const a = calcAge(c.getValue() as string); return a != null ? `${a}a` : "—"; }},
              { accessorKey: "peso", header: "Peso (kg)", cell: c => (c.getValue() as number)?.toFixed(1) },
              { accessorKey: "altura", header: "Altura (cm)" },
              { accessorKey: "imc", header: "IMC",
                cell: c => {
                  const v = c.getValue() as number;
                  const cor = v >= 40 ? "danger" : v >= 35 ? "warning" : "info";
                  return <Badge variant={cor}>{v}</Badge>;
                }},
              { accessorKey: "nu_cns", header: "CNS", cell: c => formatCNS(c.getValue() as string) },
              { accessorKey: "telefone", header: "Telefone" },
              { accessorKey: "no_equipe", header: "Equipe" },
              { accessorKey: "no_unidade_saude", header: "UBS" },
            ] as ColumnDef<any, any>[]}
            data={obesos.data?.linhas ?? []} />
        </CardBody>
      </Card>
    </div>
  );
}
