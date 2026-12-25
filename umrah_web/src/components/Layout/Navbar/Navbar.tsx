import { Language } from "@/components/Layout/Language/Language";
import { Link } from "react-router-dom";
import { Menu, PanelRight, ChevronDown } from "lucide-react";
import { type User } from "@/types/models";
import { useText } from "@/hooks/useText";
import { logout } from "@/api/axios";
import { DropdownMenu as D } from "radix-ui";
import "./Navbar.css";
export function Navbar({ user, open }: { user: User; open: () => void }) {
  const t = useText();
  return (
    <nav>
      <div className="action-group">
        <button aria-label={t("القائمة", "Menu")} onClick={open}>
          <Menu className="navbar__menu" />
          <PanelRight className="navbar__collapse" />
        </button>
        <strong className="navbar__company">
          {user.company_relationship?.company?.name}
        </strong>
      </div>
      <div className="action-group">
        <Language />
        <D.Root dir={document.dir === "rtl" ? "rtl" : "ltr"}>
          <D.Trigger className="navbar__account">
            <b className="avatar">{user.full_name[0]}</b>
            <span className="navbar__name">{user.full_name}</span>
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
  );
}
