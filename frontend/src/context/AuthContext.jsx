import React, { createContext, useContext, useState, useCallback } from "react";
import { authApi } from "../api/client.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const email = localStorage.getItem("cp_email");
    const userId = localStorage.getItem("cp_user_id");
    return email && userId ? { email, userId } : null;
  });

  const login = useCallback(async (email, password) => {
    const data = await authApi.login(email, password);
    localStorage.setItem("cp_token", data.access_token);
    localStorage.setItem("cp_email", data.email);
    localStorage.setItem("cp_user_id", data.user_id);
    setUser({ email: data.email, userId: data.user_id });
    return data;
  }, []);

  const register = useCallback(async (email, password) => {
    const data = await authApi.register(email, password);
    localStorage.setItem("cp_token", data.access_token);
    localStorage.setItem("cp_email", data.email);
    localStorage.setItem("cp_user_id", data.user_id);
    setUser({ email: data.email, userId: data.user_id });
    return data;
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem("cp_token");
    localStorage.removeItem("cp_email");
    localStorage.removeItem("cp_user_id");
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
