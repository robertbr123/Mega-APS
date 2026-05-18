import { Routes, Route, Navigate, useLocation } from "react-router-dom";
import { useState, useEffect, Suspense } from "react";
import Layout from "./components/Layout";
import {
  Dashboard,
  ComponentePage,
  IndicadorDetalhe,
  BPA,
  Cadastro,
  PacienteBusca,
  PacienteFicha,
  PSE,
  Territorio,
  MapaVisitas,
  Recalls,
  Configuracoes,
  Medicamentos,
  Nutricao,
  EncaminhamentosPage,
  Idoso,
  Financeiro,
  BolsaFamilia,
  AtencaoDomiciliar,
  Vulnerabilidade,
  Usuarios,
  Perfis,
  BemVindo,
  LicencaBloqueada,
  TrialEsgotado,
  AguardandoAprovacao,
  OfflineBloqueado,
  Login,
  PrimeiroAcesso,
  PrimeiroUsuario,
  PainelMonitor,
} from "./lib/lazyRoutes";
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

function PageFallback() {
  return (
    <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "40vh", color: "#64748b" }}>
      Carregando página...
    </div>
  );
}

function LazyPage({ children }: { children: JSX.Element }) {
  return <Suspense fallback={<PageFallback />}>{children}</Suspense>;
}

export default function App() {
  return (
    <ToastProvider>
     <AuthProvider>
      <PeriodoProvider>
        <Routes>
          <Route path="/primeiro-acesso" element={<LazyPage><PrimeiroAcesso /></LazyPage>} />
          <Route path="/primeiro-usuario" element={<LazyPage><PrimeiroUsuario /></LazyPage>} />
          <Route path="/painel" element={<LazyPage><PainelMonitor /></LazyPage>} />
          <Route path="/login" element={<SetupGuard><LicencaGuard><LazyPage><Login /></LazyPage></LicencaGuard></SetupGuard>} />
          <Route path="/" element={<SetupGuard><LicencaGuard><RequireAuth><Layout /></RequireAuth></LicencaGuard></SetupGuard>}>
            <Route index element={<LazyPage><Dashboard /></LazyPage>} />
            <Route path="isf" element={<Navigate to="/comp/ISF" replace />} />
            <Route path="isf/:codigo" element={<LazyPage><IndicadorDetalhe /></LazyPage>} />
            <Route path="comp/:componente" element={<LazyPage><ComponentePage /></LazyPage>} />
            <Route path="indicador/:codigo" element={<LazyPage><IndicadorDetalhe /></LazyPage>} />
            <Route path="pse" element={<LazyPage><PSE /></LazyPage>} />
            <Route path="territorio" element={<LazyPage><Territorio /></LazyPage>} />
            <Route path="mapa" element={<LazyPage><MapaVisitas /></LazyPage>} />
            <Route path="recalls" element={<LazyPage><Recalls /></LazyPage>} />
            <Route path="medicamentos" element={<LazyPage><Medicamentos /></LazyPage>} />
            <Route path="nutricao" element={<LazyPage><Nutricao /></LazyPage>} />
            <Route path="encaminhamentos" element={<LazyPage><EncaminhamentosPage /></LazyPage>} />
            <Route path="idoso" element={<LazyPage><Idoso /></LazyPage>} />
            <Route path="financeiro" element={<LazyPage><Financeiro /></LazyPage>} />
            <Route path="bolsa-familia" element={<LazyPage><BolsaFamilia /></LazyPage>} />
            <Route path="atencao-domiciliar" element={<LazyPage><AtencaoDomiciliar /></LazyPage>} />
            <Route path="vulnerabilidade" element={<LazyPage><Vulnerabilidade /></LazyPage>} />
            <Route path="configuracoes" element={<RequireRole roles={["admin"]}><LazyPage><Configuracoes /></LazyPage></RequireRole>} />
            <Route path="bpa" element={<LazyPage><BPA /></LazyPage>} />
            <Route path="cadastro" element={<LazyPage><Cadastro /></LazyPage>} />
            <Route path="pacientes" element={<LazyPage><PacienteBusca /></LazyPage>} />
            <Route path="pacientes/:id" element={<LazyPage><PacienteFicha /></LazyPage>} />
            <Route path="usuarios" element={<RequireRole roles={["admin"]}><LazyPage><Usuarios /></LazyPage></RequireRole>} />
            <Route path="usuarios/perfis" element={<RequireRole roles={["admin"]}><LazyPage><Perfis /></LazyPage></RequireRole>} />
            <Route path="bem-vindo" element={<LazyPage><BemVindo /></LazyPage>} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </PeriodoProvider>
     </AuthProvider>
    </ToastProvider>
  );
}
