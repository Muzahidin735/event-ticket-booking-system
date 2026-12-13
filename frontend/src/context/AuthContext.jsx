
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";

import api, { clearTokens } from "../api/axios";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [accessToken, setAccessToken] = useState(
    () => localStorage.getItem("accessToken")
  );

  const [user, setUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(
    () => Boolean(localStorage.getItem("accessToken"))
  );

  const logout = useCallback(() => {
    clearTokens();
    setAccessToken(null);
    setUser(null);
    setAuthLoading(false);
  }, []);

  const login = useCallback(async (credentials) => {
    const response = await api.post("/auth/login", credentials);

    localStorage.setItem("accessToken", response.data.access);
    localStorage.setItem("refreshToken", response.data.refresh);
    localStorage.setItem("username", credentials.username);

    setAuthLoading(true);
    setAccessToken(response.data.access);

    return response.data;
  }, []);

  useEffect(() => {
  if (!accessToken) return;

    let active = true;

    async function loadUser() {
      try {
        const response = await api.get("/auth/me/");

        if (active) {
          setUser(response.data);
        }
      } catch {
        if (active) {
          logout();
        }
      } finally {
        if (active) {
          setAuthLoading(false);
        }
      }
    }

    loadUser();

    return () => {
      active = false;
    };
  }, [accessToken, logout]);

  useEffect(() => {
    const handleLogout = () => logout();

    window.addEventListener("auth:logout", handleLogout);

    return () => {
      window.removeEventListener("auth:logout", handleLogout);
    };
  }, [logout]);

  const value = useMemo(
    () => ({
      accessToken,
      user,
      username: user?.username || localStorage.getItem("username"),
      isAuthenticated: Boolean(accessToken && user),
      isAdmin: Boolean(user?.is_staff),
      authLoading,
      login,
      logout,
    }),
    [accessToken, user, authLoading, login, logout]
  );

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

// This custom hook is intentionally exported alongside AuthProvider.
// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider.");
  }

  return context;
}
