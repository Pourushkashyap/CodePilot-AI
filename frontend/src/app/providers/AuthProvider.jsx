import React, { useCallback, useEffect, useMemo, useState } from "react";
import { authApi } from "../../services/api/auth.api.js";
import { tokenStorage } from "../../lib/tokenStorage.js";
import { AuthContext } from "./authContext.js";

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => tokenStorage.getUser());

  useEffect(() => {
    const onUnauthorized = () => setUser(null);
    window.addEventListener("cp:unauthorized", onUnauthorized);
    return () => window.removeEventListener("cp:unauthorized", onUnauthorized);
  }, []);

  const establishSession = useCallback((data) => {
    tokenStorage.saveSession(data);
    setUser({ email: data.email, userId: data.user_id });
    return data;
  }, []);

  const login = useCallback(
    async (email, password) => establishSession(await authApi.login(email, password)),
    [establishSession]
  );

  const register = useCallback(
    async (email, password) => establishSession(await authApi.register(email, password)),
    [establishSession]
  );

  const logout = useCallback(() => {
    tokenStorage.clear();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ user, login, register, logout }),
    [user, login, register, logout]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
