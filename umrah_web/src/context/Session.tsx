import {
  createContext,
  useContext,
  useState,
  useEffect,
  type ReactNode,
} from "react";
import { currentUser } from "@/api/account";
import type { User } from "@/types/models";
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
  const [user, login] = useState<User | null>(null);
  useEffect(() => {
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
  return (
    <Session.Provider value={{ user, login, refresh }}>
      {children}
    </Session.Provider>
  );
}
