import i18n from "i18next";
import { initReactI18next } from "react-i18next";
i18n.on("languageChanged", (l) => {
  document.documentElement.lang = l;
  document.documentElement.dir = l === "ar" ? "rtl" : "ltr";
  localStorage.setItem("lang", l);
});
void i18n.use(initReactI18next).init({
  lng: localStorage.lang === "en" ? "en" : "ar",
  resources: {
    ar: { translation: { error: "تعذّر إتمام العملية" } },
    en: { translation: { error: "Operation failed" } },
  },
});
export function change() {
  void i18n.changeLanguage(i18n.language === "ar" ? "en" : "ar");
}
export default i18n;
