import { Language } from "@/components/Layout/Language/Language";
import { Brand } from "@/components/Layout/Brand/Brand";
import { AppBackground } from "@/components/Layout/AppBackground/AppBackground";
import { type ReactNode } from "react";
import "./AuthLayout.css";
export function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <AppBackground mode="auth">
      <section>
        <header>
          <Brand />
          <Language />
        </header>
        {children}
      </section>
    </AppBackground>
  );
}
