import { api } from "./axios";
export const endpoints: Record<string, string> = {
  profile: "users/me/",
  settings: "companies/my-company/",
  employees: "companies/employees/",
  agents: "companies/memberships/",
};
export const url = (key: string) => endpoints[key] || key + "/";

export const recordPath = (kind: string, id?: string) =>
  url(kind) + (id ? id + "/" : "");
export const travelerPath = (id: string) =>
  recordPath("travel-requests", id) + "customers/";
export function saveRecord(
  path: string,
  body: Record<string, FormDataEntryValue>,
  action: string,
  existing: boolean,
) {
  if (action) return api.post(path + action + "/", body);
  return existing ? api.patch(path, body) : api.post(path, body);
}
