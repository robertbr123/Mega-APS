import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Licencas from "./pages/Licencas";
import LicencaForm from "./pages/LicencaForm";
import Configuracoes from "./pages/Configuracoes";
import { getToken } from "./lib/api";

function Guard({ children }: { children: JSX.Element }) {
  if (!getToken()) return <Navigate to="/login" replace />;
  return children;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<Guard><Layout /></Guard>}>
        <Route index element={<Dashboard />} />
        <Route path="licencas" element={<Licencas />} />
        <Route path="licencas/novo" element={<LicencaForm />} />
        <Route path="licencas/:id" element={<LicencaForm />} />
        <Route path="configuracoes" element={<Configuracoes />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
