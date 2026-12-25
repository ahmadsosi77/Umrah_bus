import { api } from "./axios";
export const downloadDocument = (id: string, signal: AbortSignal) =>
  api.get<Blob>("passports/documents/" + id + "/download/", {
    responseType: "blob",
    signal,
  });
