import { useSearchParams, Link, useNavigate } from "react-router-dom";
import { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Badge } from "@/components/ui/Badge";
import { formatCNS, formatCPF, fmtDate, calcAge } from "@/lib/utils";
import { Search, User, MapPin } from "lucide-react";

export default function PacienteBusca() {
  const [sp, setSp] = useSearchParams();
  const [termo, setTermo] = useState(sp.get("q") || "");
  const nav = useNavigate();

  useEffect(() => { setTermo(sp.get("q") || ""); }, [sp]);

  const { data, isLoading } = useQuery({
    queryKey: ["pac-buscar", sp.get("q")],
    queryFn: () => api.pacBuscar(sp.get("q") || "", 50),
    enabled: !!sp.get("q"),
  });

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Pacientes</h1>

      <Card>
        <CardBody>
          <form onSubmit={(e) => { e.preventDefault(); setSp({ q: termo }); }}
            className="relative flex items-center gap-2">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
            <Input value={termo} onChange={(e) => setTermo(e.target.value)}
              placeholder="Nome, CNS (15 dígitos) ou CPF (11 dígitos)..." className="pl-9" autoFocus />
          </form>
        </CardBody>
      </Card>

      {isLoading && <div className="text-slate-400">Buscando...</div>}

      {data && (
        <Card>
          <CardHeader title={`${data.total} resultado${data.total !== 1 ? "s" : ""}`} />
          <CardBody className="p-0">
            <ul className="divide-y divide-slate-100">
              {data.linhas.map((p) => {
                const age = calcAge(p.dt_nascimento);
                return (
                  <li key={p.id} onClick={() => nav(`/pacientes/${p.id}`)}
                      className="px-4 py-3 hover:bg-brand-50/40 cursor-pointer flex items-center gap-3">
                    <div className="h-10 w-10 rounded-full bg-brand-100 text-brand-700 grid place-items-center">
                      <User className="h-5 w-5" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="font-medium truncate">
                        {p.no_cidadao || <em className="text-rose-500">Nome não informado</em>}
                        {p.no_social_cidadao && <span className="ml-2 text-xs text-slate-500">({p.no_social_cidadao})</span>}
                        {p.st_faleceu === 1 && <Badge variant="danger" className="ml-2">falecido</Badge>}
                      </div>
                      <div className="text-xs text-slate-500 flex items-center gap-3 mt-0.5">
                        {age != null && <span>{age}a</span>}
                        {p.nu_cns && <span className="tabular-nums">CNS {formatCNS(p.nu_cns)}</span>}
                        {p.nu_cpf && <span className="tabular-nums">CPF {formatCPF(p.nu_cpf)}</span>}
                        {p.no_unidade_saude && <span className="flex items-center gap-0.5"><MapPin className="h-3 w-3"/>{p.no_unidade_saude}</span>}
                        {p.no_equipe && <span>{p.no_equipe}</span>}
                      </div>
                    </div>
                  </li>
                );
              })}
            </ul>
          </CardBody>
        </Card>
      )}
    </div>
  );
}
