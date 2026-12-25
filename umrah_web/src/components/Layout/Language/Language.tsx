import { Button } from "@/components/Shared/Button/Button";
import { Globe } from "lucide-react";
import { useText } from "@/hooks/useText";
import { change } from "@/locales/i18n";
import "./Language.css";
export function Language() {
  const t = useText();
  return (
    <Button className="language-switch" tone="ghost" onClick={change}>
      <Globe />
      {t("English", "العربية")}
    </Button>
  );
}
