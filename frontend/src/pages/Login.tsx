import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { api } from "@/lib/api";
import { Heart, LogIn, AlertCircle } from "lucide-react";

export default function Login() {
  const { login, user } = useAuth();
  const nav = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [mun, setMun] = useState<{ nome?: string; ibge?: string } | null>(null);

  useEffect(() => {
    if (user) {
      const destino = user.onboarded ? "/" : "/bem-vindo";
      nav(destino, { replace: true });
    }
  }, [user, nav]);
  useEffect(() => { api.municipio().then(setMun).catch(() => {}); }, []);

  async function handle(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true); setErro(null);
    try {
      await login(username, password);
      // o useEffect acima cuida do redirect para /bem-vindo se onboarded=0
    }
    catch (err: any) { setErro(err.message || "Erro"); }
    finally { setLoading(false); }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-brand-900 to-brand-950 p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md overflow-hidden">
        <div className="bg-gradient-to-r from-brand-700 to-brand-900 p-6 text-white text-center">
          <div className="inline-flex h-16 w-16 rounded-full bg-white/10 items-center justify-center mb-3">
            <Heart className="h-8 w-8" />
          </div>
          <h1 className="text-2xl font-bold">Mega APS</h1>
          <p className="text-white/80 text-sm mt-1">Gestão integrada da Atenção Primária</p>
          {mun?.nome && <p className="text-white/60 text-xs mt-2">{mun.nome} · IBGE {mun.ibge}</p>}
        </div>
        <form onSubmit={handle} className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Usuário</label>
            <input value={username} onChange={(e) => setUsername(e.target.value)} required autoFocus
              className="w-full rounded-md border border-slate-300 px-3 py-2 focus:ring-2 focus:ring-brand-500 focus:border-brand-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Senha</label>
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required
              className="w-full rounded-md border border-slate-300 px-3 py-2 focus:ring-2 focus:ring-brand-500 focus:border-brand-500 outline-none" />
          </div>
          {erro && (
            <div className="bg-rose-50 border border-rose-200 rounded-md p-3 text-sm text-rose-700 flex items-start gap-2">
              <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />{erro}
            </div>
          )}
          <button type="submit" disabled={loading}
            className="w-full bg-brand-600 hover:bg-brand-700 disabled:opacity-60 text-white font-medium rounded-md py-2.5 flex items-center justify-center gap-2 transition-colors">
            <LogIn className="h-4 w-4" />{loading ? "Entrando..." : "Entrar"}
          </button>
        </form>
      </div>
    </div>
  );
}
