import { useState, type ReactNode } from "react";
import { NavLink, Link, useLocation } from "react-router-dom";
import { PanelRight, ChevronDown, Menu } from "lucide-react";
import { DropdownMenu as D } from "radix-ui";
import { nav } from "./navigation";
import { AppBackground, Language, Brand, Modal } from "./ui";
import { logout, useText, type User } from "./core";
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
  const role =
    user.role === "admin"
      ? t("مدير الشركة", "Company administrator")
      : t("موظف", "Employee");
  const sidebar = (
    <aside>
      <Brand />
      {links.map(([url, ar, en, Icon]) => (
        <NavLink
          key={url}
          to={"/" + url}
          title={t(ar, en)}
          aria-label={t(ar, en)}
          onClick={() => set(false)}
        >
          <Icon />
          <span>{t(ar, en)}</span>
        </NavLink>
      ))}
      <footer>{role}</footer>
    </aside>
  );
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
        <div className="min-w-0">
          <nav>
            <div className="row">
              <button
                aria-label={t("القائمة", "Menu")}
                onClick={() =>
                  matchMedia("(max-width:960px)").matches
                    ? set(true)
                    : toggle(!mini)
                }
              >
                <Menu className="lg:hidden" />
                <PanelRight className="hidden lg:block" />
              </button>
              <strong className="hidden sm:block">
                {user.company_relationship?.company?.name}
              </strong>
            </div>
            <div className="row">
              <Language />
              <D.Root dir={document.dir === "rtl" ? "rtl" : "ltr"}>
                <D.Trigger className="gap-2">
                  <b className="avatar">{user.full_name[0]}</b>
                  <span className="hidden md:block">{user.full_name}</span>
                  <ChevronDown />
                </D.Trigger>
                <D.Portal>
                  <D.Content className="menu" align="end" sideOffset={10}>
                    <D.Item asChild>
                      <Link to="/profile">{t("الملف الشخصي", "Profile")}</Link>
                    </D.Item>
                    <D.Item onSelect={() => void logout().catch(() => {})}>
                      {t("تسجيل الخروج", "Sign out")}
                    </D.Item>
                  </D.Content>
                </D.Portal>
              </D.Root>
            </div>
          </nav>
          <main>
            {current !== links[0] && (
              <header className="text-white mb-5">
                <div>
                  <Link className="!text-white" to="/dashboard">
                    {t("الرئيسية", "Home")}
                  </Link>{" "}
                  / <h1 className="inline">{t(current[1], current[2])}</h1>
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
