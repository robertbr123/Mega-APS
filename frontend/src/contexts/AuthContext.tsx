import { createContext, useContext, useEffect, useState, ReactNode } from "react";

export type User = {
  id: number;
  username: string;
  full_name: string;
  email: string | null;
  role: "admin" | "gestor" | "medico" | "enfermeiro" | "odonto" | "tecnico" | "acs";
  cbo: string | null;
  cns: string | null;
  equipe_ine: string | null;
  cnes: string | null;
  microarea: string | null;
  onboarded?: number;
};

type Ctx = {
  user: User | null;
  token: string | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  isAdmin: boolean;
};

const AuthContext = createContext<Ctx | null>(null);

const TOKEN_KEY = "esus.token";
const USER_KEY = "esus.user";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(TOKEN_KEY));
  const [user, setUser] = useState<User | null>(() => {
    const s = localStorage.getItem(USER_KEY);
    return s ? JSON.parse(s) : null;
  });

  async function login(username: string, password: string) {
    const body = new URLSearchParams({ username, password });
    const res = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: "Erro" }));
      throw new Error(err.detail || "Falha no login");
    }
    const data = await res.json();
    localStorage.setItem(TOKEN_KEY, data.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));
    setToken(data.access_token);
    setUser(data.user);
  }

  function logout() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    setToken(null);
    setUser(null);
  }

  // intercepta fetch global para colocar o Bearer
  useEffect(() => {
    const origFetch = window.fetch;
    window.fetch = async (input, init = {}) => {
      const url = typeof input === "string" ? input : (input as Request).url;
      if (url.startsWith("/api") && token && !(init.headers as any)?.Authorization) {
        init.headers = { ...(init.headers || {}), Authorization: `Bearer ${token}` };
      }
      const res = await origFetch(input, init);
      if (res.status === 401 && url.startsWith("/api") && !url.includes("/auth/login")) {
        logout();
      }
      return res;
    };
    return () => { window.fetch = origFetch; };
  }, [token]);

  return (
    <AuthContext.Provider value={{ user, token, login, logout, isAdmin: user?.role === "admin" }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth fora de AuthProvider");
  return ctx;
}

// helper para checar permissão no componente
export const CAN = {
  manageUsers: (u: User | null) => u?.role === "admin",
  viewAll: (u: User | null) => !!u,
  clinical: (u: User | null) =>
    u ? ["admin", "medico", "enfermeiro", "odonto"].includes(u.role) : false,
  bucal: (u: User | null) =>
    u ? ["admin", "odonto", "medico", "enfermeiro", "gestor"].includes(u.role) : false,
};
