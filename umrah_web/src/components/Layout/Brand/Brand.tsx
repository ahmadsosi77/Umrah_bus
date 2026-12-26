import { useText } from "@/hooks/useText";
import logo from "@/assets/umrah-logo.svg";
import "./Brand.css";
export function Brand() {
  const t = useText();
  return (
    <strong className="brand">
      <img
        className="brand__logo"
        src={logo}
        alt={t("شعار عمرة باص", "Umrah Bus logo")}
      />
    </strong>
  );
}
