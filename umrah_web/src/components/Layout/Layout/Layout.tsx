import { AppBackground } from "@/components/Layout/AppBackground/AppBackground";
import { Modal } from "@/components/Shared/Modal/Modal";
import { Sidebar } from "@/components/Layout/Sidebar/Sidebar";
import { Navbar } from "@/components/Layout/Navbar/Navbar";
import { useState, type ReactNode } from "react";
import { Link, useLocation } from "react-router-dom";
import { type User } from "@/types/models";
import { useText } from "@/hooks/useText";
import { nav } from "@/routes/navigation";
import "./Layout.css";
export default function Layout({
  user,
  children,
}: {
  user: User;
  children: ReactNode;
}) {
  const [mini, toggle] = useState(false),
    [open, set] = useState(false),
    t = useText(),
    path = useLocation().pathname;
  const links = nav.filter((n) => !n[4] || user.role === "admin"),
    current = links.find((n) => path.startsWith("/" + n[0])) || links[0];
  const sidebar = <Sidebar user={user} close={() => set(false)} />;
  return (
    <AppBackground mode={current === links[0] ? "dashboard" : "operations"}>
      <div className={"shell " + (mini ? "mini" : "")}>
        <div className="desktop">{sidebar}</div>
        {open && (
          <Modal
            kind="drawer"
            close={() => set(false)}
            title={t("القائمة", "Menu")}
          >
            {sidebar}
          </Modal>
        )}
        <div className="layout__body">
          <Navbar
            user={user}
            open={() =>
              matchMedia("(max-width:960px)").matches
                ? set(true)
                : toggle(!mini)
            }
          />
          <main>
            {current !== links[0] && (
              <header className="layout__breadcrumb">
                <div>
                  <Link to="/dashboard">{t("الرئيسية", "Home")}</Link> /{" "}
                  <h1>{t(current[1], current[2])}</h1>
                </div>
              </header>
            )}
            {children}
          </main>
        </div>
      </div>
    </AppBackground>
  );
}
