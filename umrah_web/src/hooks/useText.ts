import { useTranslation } from "react-i18next";
export function useText() {
  const { i18n: i } = useTranslation();
  return (ar: string, en: string) => (i.language === "ar" ? ar : en);
}
