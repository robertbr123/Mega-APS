import { Routes, Route, Navigate, useLocation } from "react-router-dom";
import { useState, useEffect } from "react";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import ComponentePage from "./pages/ComponentePage";
import IndicadorDetalhe from "./pages/IndicadorDetalhe";
import BPA from "./pages/BPA";
import Cadastro from "./pages/Cadastro";
import PacienteBusca from "./pages/PacienteBusca";
import PacienteFicha from "./pages/PacienteFicha";
import PSE from "./pages/PSE";
import Territorio from "./pages/Territorio";
import MapaVisitas from "./pages/MapaVisitas";
import Recalls from "./pages/Recalls";
import Configuracoes from "./pages/Configuracoes";
import Medicamentos from "./pages/Medicamentos";
import Nutricao from "./pages/Nutricao";
import EncaminhamentosPage from "./pages/Encaminhamentos";
import Idoso from "./pages/Idoso";
import Financeiro from "./pages/Financeiro";
import BolsaFamilia from "./pages/BolsaFamilia";
import AtencaoDomiciliar from "./pages/AtencaoDomiciliar";
import Vulnerabilidade from "./pages/Vulnerabilidade";
import Usuarios from "./pages/Usuarios";
import Perfis from "./pages/Perfis";
import BemVindo from "./pages/BemVindo";
import LicencaBloqueada from "./pages/LicencaBloqueada";
import TrialEsgotado from "./pages/TrialEsgotado";
import AguardandoAprovacao from "./pages/AguardandoAprovacao";
import OfflineBloqueado from "./pages/OfflineBloqueado";
import Login from "./pages/Login";
import PrimeiroAcesso from "./pages/PrimeiroAcesso";
import PrimeiroUsuario from "./pages/PrimeiroUsuario";
import PainelMonitor from "./pages/PainelMonitor";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { set402Handler } from "./lib/api";
import { PeriodoProvider } from "./contexts/PeriodoContext";
import { AuthProvider, useAuth } from "./contexts/AuthContext";
import { ToastProvider } from "./contexts/ToastContext";

function RequireAuth({ children }: { children: JSX.Element }) {
  const { user } = useAuth();
  const loc = useLocation();
  if (!user) return <Navigate to="/login" state={{ from: loc }} replace />;
  return children;
}

function LicencaGuard({ children }: { children: JSX.Element }) {
  const qc = useQueryClient();
  const { data, refetch } = useQuery({
    queryKey: ["licenca-check"],
    queryFn: async () => (await fetch("/api/licenca/status")).json(),
    staleTime: 0,
    refetchInterval: 60_000,
  });

  // Quando qualquer chamada de API retornar 402, força revalidação imediata
  useEffect(() => {
    set402Handler(() => {
      qc.invalidateQueries({ queryKey: ["licenca-check"] });
      refetch();
    });
    return () => set402Handler(() => {});
  }, [qc, refetch]);

  if (data && data.valido === false) {
    if (data.status === "trial_esgotado") return <TrialEsgotado />;
    if (data.status === "aguardando_aprovacao") return <AguardandoAprovacao />;
    if (data.status === "offline_bloqueado") return <OfflineBloqueado />;
    if (data.status === "adulterado") return <LicencaBloqueada />;
    return <LicencaBloqueada />;
  }
  return children;
}

function SetupGuard({ children }: { children: JSX.Element }) {
  const loc = useLocation();
  // null = ainda carregando, true/false = valor real
  const [setupCompleto, setSetupCompleto] = useState<boolean | null>(null);

  useEffect(() => {
    let cancelado = false;
    // Timeout de segurança: após 4s assume que está ok e segue em frente
    const timer = setTimeout(() => { if (!cancelado) setSetupCompleto(true); }, 4000);

    fetch("/api/licenca/status")
      .then(r => r.json())
      .then(d => { if (!cancelado) setSetupCompleto(d?.setup_completo !== false ? true : false); })
      .catch(() => { if (!cancelado) setSetupCompleto(true); }) // erro = assume ok
      .finally(() => clearTimeout(timer));

    return () => { cancelado = true; clearTimeout(timer); };
  }, []);

  if (setupCompleto === null) {
    return (
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100vh", background: "#f8fafc" }}>
        <div style={{ textAlign: "center", color: "#64748b", fontFamily: "sans-serif" }}>
          <div style={{ fontSize: 32, marginBottom: 12 }}>⚕</div>
          <div>Carregando Mega APS...</div>
        </div>
      </div>
    );
  }

  if (!setupCompleto &&
      loc.pathname !== "/primeiro-acesso" &&
      loc.pathname !== "/primeiro-usuario")
    return <Navigate to="/primeiro-acesso" replace />;

  return children;
}

function RequireRole({ roles, children }: { roles: string[]; children: JSX.Element }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (!roles.includes(user.role)) return <Navigate to="/" replace />;
  return children;
}

export default function App() {
  return (
    <ToastProvider>
     <AuthProvider>
      <PeriodoProvider>
        <Routes>
          <Route path="/primeiro-acesso" element={<PrimeiroAcesso />} />
          <Route path="/primeiro-usuario" element={<PrimeiroUsuario />} />
          <Route path="/painel" element={<PainelMonitor />} />
          <Route path="/login" element={<SetupGuard><LicencaGuard><Login /></LicencaGuard></SetupGuard>} />
          <Route path="/" element={<SetupGuard><LicencaGuard><RequireAuth><Layout /></RequireAuth></LicencaGuard></SetupGuard>}>
            <Route index element={<Dashboard />} />
            <Route path="isf" element={<Navigate to="/comp/ISF" replace />} />
            <Route path="isf/:codigo" element={<IndicadorDetalhe />} />
            <Route path="comp/:componente" element={<ComponentePage />} />
            <Route path="indicador/:codigo" element={<IndicadorDetalhe />} />
            <Route path="pse" element={<PSE />} />
            <Route path="territorio" element={<Territorio />} />
            <Route path="mapa" element={<MapaVisitas />} />
            <Route path="recalls" element={<Recalls />} />
            <Route path="medicamentos" element={<Medicamentos />} />
            <Route path="nutricao" element={<Nutricao />} />
            <Route path="encaminhamentos" element={<EncaminhamentosPage />} />
            <Route path="idoso" element={<Idoso />} />
            <Route path="financeiro" element={<Financeiro />} />
            <Route path="bolsa-familia" element={<BolsaFamilia />} />
            <Route path="atencao-domiciliar" element={<AtencaoDomiciliar />} />
            <Route path="vulnerabilidade" element={<Vulnerabilidade />} />
            <Route path="configuracoes" element={<RequireRole roles={["admin"]}><Configuracoes /></RequireRole>} />
            <Route path="bpa" element={<BPA />} />
            <Route path="cadastro" element={<Cadastro />} />
            <Route path="pacientes" element={<PacienteBusca />} />
            <Route path="pacientes/:id" element={<PacienteFicha />} />
            <Route path="usuarios" element={<RequireRole roles={["admin"]}><Usuarios /></RequireRole>} />
            <Route path="usuarios/perfis" element={<RequireRole roles={["admin"]}><Perfis /></RequireRole>} />
            <Route path="bem-vindo" element={<BemVindo />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </PeriodoProvider>
     </AuthProvider>
    </ToastProvider>
  );
}
