import { useText } from "@/hooks/useText";
import "./Brand.css";
export function Brand() {
  const t = useText();
  return <strong className="brand">{t("عمرة باص", "Umrah Bus")}</strong>;
}
