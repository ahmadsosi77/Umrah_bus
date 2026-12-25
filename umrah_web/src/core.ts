import axios from "axios";
import { QueryClient } from "@tanstack/react-query";
import i18n from "i18next";
import { initReactI18next, useTranslation } from "react-i18next";
export const query = new QueryClient({
  defaultOptions: { queries: { retry: false, gcTime: 0 } },
});
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/",
  timeout: 20000,
});
export type User = {
  id: string;
  name: string;
  full_name: string;
  is_active?: boolean;
  role: "admin" | "user" | "agent";
  company_relationship?: { kind: string; company?: { name: string } };
};
export type Page<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};
type Tokens = { access: string; refresh: string };
let generation = 0;
let keys: Tokens | undefined, pending: Promise<Tokens> | undefined;
export function session(value?: Tokens) {
  generation++;
  keys = value;
  pending = undefined;
  query.clear();
}
export async function logout() {
  const refresh = keys?.refresh;
  try {
    await api.post("users/logout/", { refresh });
  } finally {
    expire();
  }
}
function expire() {
  session();
  window.dispatchEvent(new Event("expired"));
}
api.interceptors.request.use((c) => {
  Object.assign(c, { generation });
  if (keys) c.headers.Authorization = "Bearer " + keys.access;
  c.headers["Accept-Language"] = i18n.language;
  return c;
});
api.interceptors.response.use(
  (r) => r,
  async (e) => {
    const c = e.config,
      old = keys;
    if (
      !c ||
      !old ||
      c.generation !== generation ||
      e.response?.status !== 401 ||
      c.retry ||
      c.url === "users/logout/"
    )
      throw e;
    c.retry = true;
    if (c.headers.Authorization === "Bearer " + old.access) {
      pending ??= axios
        .post<Tokens>(
          "users/refresh/",
          { refresh: old.refresh },
          { baseURL: api.defaults.baseURL, timeout: 15000 },
        )
        .then((r) => r.data);
      try {
        const fresh = await pending;
        if (keys === old) {
          keys = fresh;
          pending = undefined;
        }
        if (keys !== fresh) throw e;
      } catch {
        if (keys === old) expire();
        throw e;
      }
    }
    return api(c);
  },
);
export function message(e: unknown) {
  const d = axios.isAxiosError(e) && e.response?.data;
  return (
    (d?.fields && Object.values(d.fields).flat().join(" ")) ||
    d?.message ||
    i18n.t("error")
  );
}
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
export function useText() {
  const { i18n: i } = useTranslation();
  return (ar: string, en: string) => (i.language === "ar" ? ar : en);
}
export function change() {
  void i18n.changeLanguage(i18n.language === "ar" ? "en" : "ar");
}
