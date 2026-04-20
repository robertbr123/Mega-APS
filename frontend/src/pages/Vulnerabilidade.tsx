import { useState } from "react";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { ColumnDef } from "@tanstack/react-table";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { DataTable } from "@/components/ui/DataTable";
import { Badge } from "@/components/ui/Badge";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { Paginacao } from "@/components/ui/Paginacao";
import { fmtInt, cn } from "@/lib/utils";
import { ShieldAlert, Users, Search } from "lucide-react";

async function get<T>(url: string): Promise<T> {
  const r = await fetch(`/api${url}`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

function pctStr(v: any): string {
  const n = v == null ? NaN : typeof v === "number" ? v : parseFloat(v);
  return isFinite(n) ? `${n.toFixed(1)}%` : "—";
}

function BarraDist({ dados, label }: { dados: any[]; label: string }) {
  const total = (dados ?? []).reduce((s, x) => s + (x.n || 0), 0) || 1;
  return (
    <div className="space-y-1.5">
      {(dados ?? []).slice(0, 6).map((x: any, i: number) => {
        const nome = Object.values(x).find((v: any) => typeof v === "string") as string;
        const pct = Math.round(100 * (x.n || 0) / total);
        return (
          <div key={i}>
            <div className="flex justify-between text-xs">
              <span className="truncate pr-2" title={nome}>{nome || "Não informado"}</span>
              <span className="tabular-nums text-slate-500">{fmtInt(x.n)} · {pct}%</span>
            </div>
            <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
              <div className="h-full bg-brand-500" style={{ width: `${pct}%` }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}

const PAGE_SIZE = 50;

export default function Vulnerabilidade() {
  const [page, setPage] = useState(1);
  const [buscaInput, setBuscaInput] = useState("");
  const [busca, setBusca] = useState("");

  const social = useQuery({ queryKey: ["vu", "social"], queryFn: () => get<any>("/vulnerabilidade/social") });
  const ma = useQuery({
    queryKey: ["vu", "ma", page, busca],
    queryFn: () => get<any>(`/vulnerabilidade/microareas?page=${page}&page_size=${PAGE_SIZE}&q=${encodeURIComponent(busca)}`),
    placeholderData: keepPreviousData,
  });

  const s = social.data || {};

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold flex items-center gap-2">
          <ShieldAlert className="h-6 w-6 text-rose-600" /> Vulnerabilidade Territorial
        </h1>
        <p className="text-sm text-slate-500">
          Estratificação socioeconômica e sanitária dos domicílios, por microárea.
        </p>
      </div>

      {social.isLoading && <Card><CardBody className="text-slate-400 py-8 text-center">Carregando perfil social...</CardBody></Card>}
      {social.error && <Card><CardBody className="text-rose-600">Erro ao carregar: {(social.error as Error).message}</CardBody></Card>}

      {!social.isLoading && !social.error && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Card>
            <CardHeader title="Raça / cor" />
            <CardBody><BarraDist dados={s.raca_cor} label="raca" /></CardBody>
          </Card>
          <Card>
            <CardHeader title="Escolaridade" />
            <CardBody><BarraDist dados={s.escolaridade} label="escolaridade" /></CardBody>
          </Card>
          <Card>
            <CardHeader title="Abastecimento de água" />
            <CardBody><BarraDist dados={s.abastecimento_agua} label="agua" /></CardBody>
          </Card>
          <Card>
            <CardHeader title="Destino do lixo" />
            <CardBody><BarraDist dados={s.destino_lixo} label="destino" /></CardBody>
          </Card>
          <Card>
            <CardHeader title="Esgotamento sanitário" />
            <CardBody><BarraDist dados={s.esgoto} label="esgoto" /></CardBody>
          </Card>
        </div>
      )}

      <Card>
        <CardHeader
          title={<span className="flex items-center gap-2"><Users className="h-4 w-4"/>Microáreas ordenadas por vulnerabilidade</span>}
          subtitle={`${fmtInt(ma.data?.total ?? 0)} microáreas · score 0-100% (maior = pior) · página ${ma.data?.page ?? 1} de ${ma.data?.total_pages ?? 1}`}
          right={
            <form onSubmit={(e) => { e.preventDefault(); setBusca(buscaInput.trim()); setPage(1); }}
              className="flex gap-2">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-slate-400" />
                <Input value={buscaInput} onChange={(e) => setBuscaInput(e.target.value)}
                  placeholder="UBS, equipe ou MA..." className="pl-9 w-64" />
              </div>
              <Button type="submit" size="sm">Buscar</Button>
              {busca && <Button type="button" variant="ghost" size="sm"
                onClick={() => { setBusca(""); setBuscaInput(""); setPage(1); }}>Limpar</Button>}
            </form>
          }
        />
        <CardBody className="p-0">
          {ma.isLoading && <div className="p-6 text-center text-slate-400">Calculando scores...</div>}
          {!ma.isLoading && (
            <>
              <DataTable compact
                columns={[
                  { accessorKey: "no_unidade_saude", header: "UBS" },
                  { accessorKey: "no_equipe", header: "Equipe" },
                  { accessorKey: "microarea", header: "MA" },
                  { accessorKey: "total_domicilios", header: "Domicílios", cell: c => fmtInt(c.getValue() as number) },
                  { accessorKey: "pct_sem_agua",    header: "Sem água",     cell: c => pctStr(c.getValue()) },
                  { accessorKey: "pct_sem_esgoto",  header: "Sem esgoto",   cell: c => pctStr(c.getValue()) },
                  { accessorKey: "pct_sem_energia", header: "Sem energia",  cell: c => pctStr(c.getValue()) },
                  { accessorKey: "pct_lixo_ruim",   header: "Lixo ruim",    cell: c => pctStr(c.getValue()) },
                  { accessorKey: "score_vulnerabilidade", header: "Score",
                    cell: c => {
                      const raw = c.getValue();
                      const v = raw == null ? 0 : typeof raw === "number" ? raw : parseFloat(raw as string);
                      return <Badge variant={v >= 75 ? "danger" : v >= 50 ? "warning" : v >= 25 ? "info" : "success"}>
                        {pctStr(v)}
                      </Badge>;
                    }},
                ] as ColumnDef<any, any>[]}
                data={ma.data?.linhas ?? []} />
              <Paginacao page={ma.data?.page ?? 1} totalPages={ma.data?.total_pages ?? 1}
                total={ma.data?.total ?? 0} pageSize={PAGE_SIZE} onPage={setPage} />
            </>
          )}
        </CardBody>
      </Card>
    </div>
  );
}
