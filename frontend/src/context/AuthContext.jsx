import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { logout as logoutRequest } from "../api/client";

const AuthContext = createContext(null);

const TOKEN_KEY = "algoritmika_token";
const ROLE_KEY = "algoritmika_role";
const USER_KEY = "algoritmika_user";
const STUDENT_KEY = "algoritmika_student";
const LAST_ACTIVITY_KEY = "algoritmika_last_activity";
const INACTIVITY_MS = 30 * 60 * 1000;

function loadUser() {
  const raw = localStorage.getItem(USER_KEY);
  if (raw) {
    return JSON.parse(raw);
  }
  const legacy = localStorage.getItem(STUDENT_KEY);
  return legacy ? JSON.parse(legacy) : null;
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY));
  const [role, setRole] = useState(() => localStorage.getItem(ROLE_KEY) || "student");
  const [user, setUser] = useState(loadUser);

  const login = (payload) => {
    const nextRole = payload.role || "student";
    const nextUser = payload.user || payload.student;

    setToken(payload.token);
    setRole(nextRole);
    setUser(nextUser);
    localStorage.setItem(TOKEN_KEY, payload.token);
    localStorage.setItem(ROLE_KEY, nextRole);
    localStorage.setItem(USER_KEY, JSON.stringify(nextUser));

    if (nextRole === "student") {
      localStorage.setItem(STUDENT_KEY, JSON.stringify(nextUser));
    } else {
      localStorage.removeItem(STUDENT_KEY);
    }
    localStorage.setItem(LAST_ACTIVITY_KEY, String(Date.now()));
  };

  const logout = useCallback(() => {
    const currentToken = token || localStorage.getItem(TOKEN_KEY);
    if (currentToken) {
      logoutRequest(currentToken).catch(() => {});
    }
    setToken(null);
    setRole("student");
    setUser(null);
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(ROLE_KEY);
    localStorage.removeItem(USER_KEY);
    localStorage.removeItem(STUDENT_KEY);
    localStorage.removeItem(LAST_ACTIVITY_KEY);
  }, [token]);

  useEffect(() => {
    if (!token) return undefined;

    const markActivity = () => {
      localStorage.setItem(LAST_ACTIVITY_KEY, String(Date.now()));
    };

    const checkInactivity = () => {
      const last = Number(localStorage.getItem(LAST_ACTIVITY_KEY) || Date.now());
      if (Date.now() - last > INACTIVITY_MS) {
        logout();
      }
    };

    markActivity();
    const intervalId = setInterval(checkInactivity, 60 * 1000);
    window.addEventListener("mousemove", markActivity);
    window.addEventListener("keydown", markActivity);
    window.addEventListener("click", markActivity);
    window.addEventListener("scroll", markActivity);

    return () => {
      clearInterval(intervalId);
      window.removeEventListener("mousemove", markActivity);
      window.removeEventListener("keydown", markActivity);
      window.removeEventListener("click", markActivity);
      window.removeEventListener("scroll", markActivity);
    };
  }, [token, logout]);

  const value = useMemo(
    () => ({
      token,
      role,
      user,
      student: role === "student" ? user : null,
      teacher: role === "teacher" ? user : null,
      admin: role === "admin" ? user : null,
      login,
      logout,
      isAuthenticated: Boolean(token),
      isStudent: role === "student" && Boolean(token),
      isTeacher: role === "teacher" && Boolean(token),
      isAdmin: role === "admin" && Boolean(token),
    }),
    [token, role, user]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return ctx;
}
