import {
  createContext,
  useContext,
  useState,
  useEffect,
  type ReactNode,
} from "react";
import { currentUser } from "@/api/account";
import type { User } from "@/types/models";
import { session, renew } from "@/api/axios";
const Session = createContext<{
  user: User | null;
  login: (user: User | null) => void;
  refresh: () => void;
} | null>(null);
export function useSession() {
  const value = useContext(Session);
  if (!value) throw Error("Missing session");
  return value;
}
export function SessionProvider({ children }: { children: ReactNode }) {
  const [restoring, ready] = useState(
    () => !!sessionStorage.getItem("bus-user"),
  );
  const [user, login] = useState<User | null>(null);
  useEffect(() => {
    const id = sessionStorage.getItem("bus-user");
    if (id)
      renew()
        .then(async (tokens) => {
          session(tokens);
          const u = await currentUser();
          if (
            u.id !== id ||
            !u.is_active ||
            !u.company_relationship?.company ||
            !["admin", "user"].includes(u.role)
          )
            throw Error("Invalid session");
          login(u);
        })
        .catch(() => {
          session();
          login(null);
        })
        .finally(() => ready(false));
    function clear() {
      login(null);
    }
    window.addEventListener("expired", clear);
    return () => window.removeEventListener("expired", clear);
  }, []);
  function refresh() {
    currentUser()
      .then((data) => login((old) => (old?.id === data.id ? data : old)))
      .catch(() => login(null));
  }
  if (restoring)
    return (
      <div className="app-loading" role="status">
        …
      </div>
    );
  return (
    <Session.Provider value={{ user, login, refresh }}>
      {children}
    </Session.Provider>
  );
}
