import {
  Component,
  type ReactNode,
  lazy,
  Suspense,
  useEffect,
  useState,
} from "react";
import { Navigate, useLocation } from "react-router-dom";
import { api, useText, type User } from "./core";
import { nav } from "./navigation";
import Layout from "./Layout";
const Auth = lazy(() => import("./Auth")),
  Dashboard = lazy(() => import("./Dashboard")),
  Records = lazy(() => import("./Records")),
  Preview = import.meta.env.DEV ? lazy(() => import("./Preview")) : null;
function Routes() {
  const { pathname } = useLocation(),
    [user, set] = useState<User | null>(null),
    t = useText();
  useEffect(() => {
    function clear() {
      set(null);
    }
    window.addEventListener("expired", clear);
    return () => window.removeEventListener("expired", clear);
  }, []);
  if (
    Preview &&
    ["/dev/template", "/dev/auth-layout", "/dev/components"].includes(pathname)
  )
    return <Preview />;
  if (
    [
      "/login",
      "/forgot-password",
      "/reset-password",
      "/verify-email",
      "/resend-verification",
    ].includes(pathname)
  )
    return user ? (
      <Navigate to="/dashboard" />
    ) : (
      <Auth key={pathname} login={set} />
    );
  if (!user)
    return (
      <Navigate
        replace
        to="/login"
        state={{ from: pathname === "/" ? "/dashboard" : pathname }}
      />
    );
  if (pathname === "/") return <Navigate replace to="/dashboard" />;
  const [, kind, id, mode] = pathname.split("/"),
    admin = user.role === "admin";
  const item = nav.find(
    (n) => pathname === "/" + n[0] || pathname.startsWith("/" + n[0] + "/"),
  );
  const valid =
    pathname === "/profile/change-password" ||
    pathname === "/settings/company" ||
    pathname === "/agents/membership-requests" ||
    (!id && kind !== "settings") ||
    ([
      "customers",
      "employees",
      "contracts",
      "agents",
      "passports",
      "travel-requests",
    ].includes(kind) &&
      (/^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(id) ||
        id === "new") &&
      (!mode || mode === "edit") &&
      pathname.split("/").length <= 4);
  const editing = mode === "edit" || id === "new";
  const denied =
    (item?.[4] && !admin) ||
    (editing &&
      kind !== "customers" &&
      (!admin || !["employees", "contracts"].includes(kind)));
  return (
    <Layout user={user}>
      {!item || !valid || denied ? (
        <section>
          {denied
            ? t("غير مصرح", "Access denied")
            : t("الصفحة غير موجودة", "Page missing")}
        </section>
      ) : kind === "dashboard" ? (
        <Dashboard user={user} />
      ) : pathname === "/profile/change-password" ? (
        <Auth login={set} />
      ) : (
        <Records
          key={pathname}
          kind={kind}
          id={id}
          edit={editing}
          admin={admin}
          refresh={() =>
            void api
              .get<User>("users/me/")
              .then((r) => set((old) => (old ? r.data : null)))
              .catch(() => set(null))
          }
        />
      )}
    </Layout>
  );
}
class Boundary extends Component<{ children: ReactNode }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? (
      <section role="alert">
        <a href="/login">
          {document.documentElement.lang === "ar"
            ? "حدث خطأ. العودة لتسجيل الدخول"
            : "Something went wrong. Return to sign in"}
        </a>
      </section>
    ) : (
      this.props.children
    );
  }
}
export default function App() {
  return (
    <Suspense
      fallback={
        <div role="status" className="text-white">
          …
        </div>
      }
    >
      <Boundary>
        <Routes />
      </Boundary>
    </Suspense>
  );
}
