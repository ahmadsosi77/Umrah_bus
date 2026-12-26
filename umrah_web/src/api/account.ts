import { api, browserHeaders } from "./axios";
import type { User } from "@/types/models";
export const currentUser = async () => (await api.get<User>("users/me/")).data;
export const submitAccount = (operation: string, data: unknown) =>
  api.post(
    "users/" + operation + "/",
    data,
    operation === "login"
      ? { headers: browserHeaders, withCredentials: true }
      : {},
  );
