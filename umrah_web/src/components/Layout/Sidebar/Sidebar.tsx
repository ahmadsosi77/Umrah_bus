import { Brand } from "@/components/Layout/Brand/Brand";
import { NavLink } from "react-router-dom";
import { type User } from "@/types/models";
import { useText } from "@/hooks/useText";

import { nav } from "@/routes/navigation";
import "./Sidebar.css";
export function Sidebar({ user, close }: { user: User; close: () => void }) {
  const t = useText(),
    links = nav.filter((n) => !n[4] || user.role === "admin");
  const role =
    user.role === "admin"
      ? t("مدير الشركة", "Company administrator")
      : t("موظف", "Employee");
  return (
    <aside>
      <Brand />
      {links.map(([url, ar, en, Icon]) => (
        <NavLink
          key={url}
          to={"/" + url}
          title={t(ar, en)}
          aria-label={t(ar, en)}
          onClick={close}
        >
          <Icon />
          <span>{t(ar, en)}</span>
        </NavLink>
      ))}
      <footer>{role}</footer>
    </aside>
  );
}
