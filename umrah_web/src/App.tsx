import { Component, Suspense, type ReactNode } from "react";
import { SessionProvider } from "@/context/Session";
import AppRoutes from "@/routes/AppRoutes";
import "./App.css";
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
        <div role="status" className="app-loading">
          …
        </div>
      }
    >
      <Boundary>
        <SessionProvider>
          <AppRoutes />
        </SessionProvider>
      </Boundary>
    </Suspense>
  );
}
