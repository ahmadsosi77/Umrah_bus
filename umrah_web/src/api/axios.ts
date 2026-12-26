import axios from "axios";
import { QueryClient } from "@tanstack/react-query";
import i18n from "@/locales/i18n";
export const query = new QueryClient({
  defaultOptions: { queries: { retry: false, gcTime: 0 } },
});
export const api = axios.create({
  baseURL: import.meta.env.DEV
    ? "/api/"
    : import.meta.env.VITE_API_BASE_URL || "/api/",
  timeout: 20000,
});
type Tokens = { access: string };
export const browserHeaders = { "X-Bus-Session": "browser" };
export function renew() {
  const request = async () =>
    (
      await axios.post<Tokens>(
        "users/refresh/",
        {},
        {
          baseURL: api.defaults.baseURL,
          headers: {
            ...browserHeaders,
            "X-Bus-User": sessionStorage.getItem("bus-user"),
          },
          timeout: 15000,
          withCredentials: true,
        },
      )
    ).data;
  return navigator.locks
    ? navigator.locks.request("bus-refresh", request)
    : request();
}
let generation = 0;
let keys: Tokens | undefined, pending: Promise<Tokens> | undefined;
export function session(value?: Tokens) {
  if (!value) sessionStorage.removeItem("bus-user");
  generation++;
  keys = value;
  pending = undefined;
  query.clear();
}
export async function logout() {
  sessionStorage.removeItem("bus-user");
  try {
    await api.post(
      "users/logout/",
      {},
      { headers: browserHeaders, withCredentials: true },
    );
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
      pending ??= renew();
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
